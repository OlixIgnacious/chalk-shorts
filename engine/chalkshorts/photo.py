"""A cartoon living in a real photograph. Every position is in the photo's own pixels, and everything known about the photo is in one map file.

  ./py -m chalkshorts.photo clean IMG_1234.jpg photo.png          upright, no metadata, at most 4000 pixels: work from this copy only
  ./py -m chalkshorts.photo grid photo.png grid.png [x0 y0 x1 y1]  the photo, or part of it enlarged, under a ruler
  ./py -m chalkshorts.photo snap scene.json mug [reach]            pull a traced outline onto the real edge, within reach pixels (12)
  ./py -m chalkshorts.photo check scene.json check.png             every outline over the photo, enlarged, and a mouse behind each one
"""
import json
import math
import sys
from pathlib import Path
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy.ndimage import gaussian_filter, map_coordinates
from .canvas import FONT, Canvas
from .cast import toon
from .film import FPS, H, W, Film
from .lettering import brush
from .motion import ease, pop, ring
from .shapes import smooth

SS = 2
LIGHT = dict(tint=[1., .965, .90], dim=.90, lift=.022, soft=.55, shade=[.86, .94, 1.], lean=[4, 4], fall=None)
oval = lambda x, y, rx, ry, r=0: [(x + rx * math.cos(a) * math.cos(r) - ry * math.sin(a) * math.sin(r), y + rx * math.cos(a) * math.sin(r) + ry * math.sin(a) * math.cos(r)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]


class Clear(Canvas):
    """The same ink on clear film."""
    def __init__(self, view):
        super().__init__(W, H, SS)
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * SS, H * SS)
        self.begin()
        x, y, k = view
        self.c.scale(k, k), self.c.translate(-x, -y)
        self.base = self.c.get_matrix()

    def rgba(self):
        self.s.flush()
        a = np.ndarray((H * SS, W * SS, 4), np.uint8, self.s.get_data(), strides=(self.s.get_stride(), 4, 1)).astype(np.float32) / 255
        return a.reshape(H, SS, W, SS, 4).mean((1, 3))[..., [2, 1, 0, 3]]


class Scene:
    """The map: photo, outlines (name: points round it), views (name: left, top, enlargement), light, and blur (left, top, right, bottom, radius)."""
    def __init__(self, path):
        self.path = Path(path)
        d = json.loads(self.path.read_text())
        self.photo = np.asarray(Image.open(self.path.parent / d["photo"]).convert("RGB"), np.float32) / 255
        self.h, self.w = self.photo.shape[:2]
        self.outlines, self.light = d.get("outlines", {}), dict(LIGHT, **d.get("light", {}))
        self.views = {k: tuple(v) for k, v in d.get("views", {}).items()}
        for n, (x, y, k) in self.views.items():
            if x < 0 or y < 0 or x + W / k > self.w + 1 or y + H / k > self.h + 1:
                raise ValueError(f"view {n} runs off the photo ({self.w} x {self.h}): it needs {W / k:.0f} x {H / k:.0f} from ({x}, {y})")
        if "white" in self.light:                                    # something white in the photo tells what white is in this room
            x, y, r = self.light["white"]
            c = np.percentile(self.photo[int(y - r):int(y + r), int(x - r):int(x + r)].reshape(-1, 3), 90, axis=0)
            self.light.update(tint=(c / c.max()).tolist(), dim=d["light"].get("dim", float(np.clip(c.max(), .55, .97))))
        for x0, y0, x1, y1, r in d.get("blur", []):
            self.photo = self.photo.copy() if not self.photo.flags.writeable else self.photo
            m = np.zeros((self.h, self.w), np.float32)
            m[int(y0):int(y1), int(x0):int(x1)] = 1
            b = np.s_[max(0, int(y0 - 3 * r)):int(y1 + 3 * r), max(0, int(x0 - 3 * r)):int(x1 + 3 * r)]
            q = gaussian_filter(m[b], r * .3)[..., None]
            self.photo[b] = self.photo[b] * (1 - q) + gaussian_filter(self.photo[b], (r, r, 0)) * q

    def points(self, what):
        return self.outlines[what] if isinstance(what, str) else what


class Shot:
    """One frame: the photograph seen through a view, and what is put on it."""
    def __init__(self, scene, view, t=None, base=None):
        self.scene, self.v, self.t, self.light = scene, view, t, scene.light
        self.zoom, self.memo = (1., 0, 0), {}
        if base is None:
            x, y, k = view
            self.X, self.Y = np.meshgrid(x + (np.arange(W) + .5) / k, y + (np.arange(H) + .5) / k)
            self.grain = np.random.default_rng(4).standard_normal((H, W)).astype(np.float32)
            self.im = self.sample(scene.photo)
        else:
            self.X, self.Y, self.grain, self.im, self.memo = base.X, base.Y, base.grain, base.im.copy(), base.memo
            self.__dict__.update({k: v for k, v in base.__dict__.items() if k not in self.__dict__})

    def sample(self, a):
        return np.stack([map_coordinates(a[..., i], [self.Y - .5, self.X - .5], order=1, mode="nearest") for i in range(3)], -1)

    # ---- where things are ----
    def _box(self, x0, y0, x1, y1):
        y0, x0 = min(H, max(0, int(y0))), min(W, max(0, int(x0)))
        return np.s_[y0:max(y0, min(H, int(y1) + 1)), x0:max(x0, min(W, int(x1) + 1))]

    def patch(self, pts, soft=.7, bend=True):
        """A soft-edged shape: which part of the frame it is in, and how much of it is there."""
        x, y, k = self.v
        p = np.array(self.scene.points(pts), float)
        p, m = (np.array(smooth(p) if bend else p) - (x, y)) * k, 4 * soft + 3
        b = self._box(p[:, 0].min() - m, p[:, 1].min() - m, p[:, 0].max() + m, p[:, 1].max() + m)
        w, h = b[1].stop - b[1].start, b[0].stop - b[0].start
        if w <= 0 or h <= 0:
            return None, None
        s = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
        q = cairo.Context(s)
        for i, (a, c) in enumerate(p):
            (q.line_to if i else q.move_to)(a - b[1].start, c - b[0].start)
        q.fill(), s.flush()
        return b, gaussian_filter(np.ndarray((h, s.get_stride()), np.uint8, s.get_data())[:, :w].astype(np.float32) / 255, soft)

    def mask(self, what, soft=.7, bend=True):
        """1 inside an outline (a name from the map, or points), 0 outside. Named ones are kept, so asking again costs nothing."""
        key = (what, soft, bend) if isinstance(what, str) else None
        if key in self.memo:
            return self.memo[key]
        m = np.zeros((H, W), np.float32)
        b, q = self.patch(what, soft, bend)
        if b:
            m[b] = q
        if key:
            self.memo[key] = m
        return m

    def behind(self, *what):
        """What is left of a drawing that stands behind these."""
        m = np.ones((H, W), np.float32)
        for w in what:
            m = m * (1 - self.mask(w))
        return m

    # ---- light and shadow ----
    def dark(self, pts, a, soft, keep=None):
        b, m = self.patch(pts, soft)
        if b and a > .004:
            m = m if keep is None else m * keep[b]
            self.im[b] *= 1 - a * m[..., None] * np.array(self.light["shade"], np.float32)

    def feet(self, *spots, keep=None, lift=0.):
        """Where shoes (x, y, half width) meet the table: a hard line close in and a soft pool round it. lift (0 to 1): the higher, the softer and fainter."""
        dx, dy = self.light["lean"]
        for x, y, r in spots:
            self.dark(oval(x + dx, y + dy, r * 1.5, r * .42), .34 * (1 - .7 * lift), 11, keep), self.dark(oval(x + dx, y + 1, r, r * .16), .62 * max(0, 1 - 2.5 * lift), 3, keep)

    def glow(self, x, y, r, col, a):
        k = self.v[2]
        X, Y, R = (x - self.v[0]) * k, (y - self.v[1]) * k, r * k
        b = self._box(X - 3 * R, Y - 3 * R, X + 3 * R, Y + 3 * R)
        yy, xx = np.mgrid[b]
        self.im[b] += (a * np.exp(-((xx - X) ** 2 + (yy - Y) ** 2) / R ** 2))[..., None].astype(np.float32) * np.array(col, np.float32)

    def steam(self, x, y, a, seed=0., up=290):
        """It climbs, sways, spreads and goes."""
        k, q = self.v[2], 6
        yy, xx = np.mgrid[0:H:q, 0:W:q].astype(np.float32)
        px, py = xx / k + self.v[0], yy / k + self.v[1]
        h, t = (y - py) / up, self.t or 0
        c = x + (16 + 26 * h) * np.sin(5.2 * h - 2.1 * t + seed) + 9 * np.sin(11 * h - 3.3 * t + 2 * seed)
        w = 9 + 24 * np.clip(h, 0, 1)
        g = a * np.exp(-((px - c) / w) ** 2) * np.clip(h * 5, 0, 1) * np.clip(1 - h, 0, 1) ** 1.3 * (.7 + .3 * np.sin(7 * h - 4 * t + seed))
        g = np.asarray(Image.fromarray(g.astype(np.float32)).resize((W, H), Image.BICUBIC))[..., None]
        self.im += (1 - self.im) * np.clip(g, 0, 1)

    def ripple(self, x, y, rx, ry, a, keep, col=(.93, .78, .60), tilt=0.):
        """Two rings on a liquid; keep is the liquid's mask."""
        for k, g in ((1.0, a), (1.45, a * .55)):
            b, m = self.patch(oval(x, y, rx * k, ry * k, tilt), .8)
            c, n = self.patch(oval(x, y, max(1, rx * k - 4), max(1, ry * k - 2.4), tilt), .8)
            if b and c:
                full = np.zeros((b[0].stop - b[0].start, b[1].stop - b[1].start), np.float32)
                full[c[0].start - b[0].start:c[0].stop - b[0].start, c[1].start - b[1].start:c[1].stop - b[1].start] = n
                m = (np.clip(m - full, 0, 1) * keep[b] * g)[..., None]
                self.im[b] = self.im[b] * (1 - m) + np.array(col, np.float32) * m

    def above(self, x, y, rx, bulge=7, tilt=0.):
        """Everything over a liquid's surface, where it meets something rx wide at (x, y): keep for someone standing in it."""
        return np.clip((y + tilt * (self.X - x) + bulge * np.sqrt(np.clip(1 - ((self.X - x) / rx) ** 2, 0, 1)) - self.Y) / 1.2 + .5, 0, 1).astype(np.float32)

    # ---- putting things in ----
    def toon(self, fn, keep=None, tint=None, a=1.):
        """Draw with fn(c). keep is 1 where the drawing shows: behind("mug"), a mask, or two multiplied."""
        c = Clear(self.v)
        c.t = self.t
        fn(c)
        c.s.flush()
        r = np.ndarray((H * SS, W * SS, 4), np.uint8, c.s.get_data(), strides=(c.s.get_stride(), 4, 1))
        on = r[::2, ::2, 3] > 0
        ys, xs = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
        if not len(ys):
            return
        b, L = self._box(xs[0] - 4, ys[0] - 4, xs[-1] + 4, ys[-1] + 4), self.light
        q = r[b[0].start * SS:b[0].stop * SS, b[1].start * SS:b[1].stop * SS].astype(np.float32) / 255
        q = gaussian_filter(q.reshape(q.shape[0] // SS, SS, q.shape[1] // SS, SS, 4).mean((1, 3))[..., [2, 1, 0, 3]], (L["soft"], L["soft"], 0))
        if keep is not None:
            q = q * keep[b][..., None]
        q = q * a
        col, al = q[..., :3], q[..., 3:]
        if tint is not None:
            col = col * np.array(tint, np.float32)
        col = (col * L["dim"] + L["lift"] * al) * np.array(L["tint"], np.float32)
        if L["fall"]:                                                # (y, further, how much): the light falls off towards us
            y, d, g = L["fall"]
            col = col * (1.0 - g * np.clip((self.Y[b] - y) / d, 0, 1)[..., None])
        self.im[b] = self.im[b] * (1 - al) + col + self.grain[b][..., None] * .012 * al

    def stamp(self, what, x, y, rot=0, sx=1., sy=1., keep=None):
        """A real piece of the photo, cut out along its outline and put with its middle at (x, y)."""
        k, P = self.v[2], self.scene.photo
        p = np.array(smooth(self.scene.points(what)), float)
        cx, cy = (p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2
        N = int(max(np.ptp(p[:, 0]), np.ptp(p[:, 1])) / 2 + 12)
        R = 1.05 * np.hypot((p[:, 0].max() - cx) * abs(sx), (p[:, 1].max() - cy) * abs(sy)) + 6
        b = self._box((x - R - self.v[0]) * k, (y - R - self.v[1]) * k, (x + R - self.v[0]) * k, (y + R - self.v[1]) * k)
        if b[0].stop <= b[0].start or b[1].stop <= b[1].start:
            return
        r = math.radians(-rot)
        c, d = self.X[b] - x, self.Y[b] - y
        e, f = (c * math.cos(r) - d * math.sin(r)) / sx + cx, (c * math.sin(r) + d * math.cos(r)) / sy + cy
        s = cairo.ImageSurface(cairo.FORMAT_A8, 2 * N, 2 * N)
        q = cairo.Context(s)
        for i, (g, h) in enumerate(p):
            (q.line_to if i else q.move_to)(g - cx + N, h - cy + N)
        q.fill(), s.flush()
        m = gaussian_filter(map_coordinates(np.ndarray((2 * N, s.get_stride()), np.uint8, s.get_data())[:, :2 * N].astype(np.float32) / 255, [f - cy + N, e - cx + N], order=1), .7)
        if keep is not None:
            m = m * keep[b]
        o = np.s_[max(0, int(cy - N - 9)):int(cy + N + 9), max(0, int(cx - N - 9)):int(cx + N + 9)]
        im = np.stack([map_coordinates(P[o][..., i], [f - o[0].start, e - o[1].start], order=1, mode="nearest") for i in range(3)], -1)
        self.im[b] = self.im[b] * (1 - m[..., None]) + im * m[..., None]

    def heal(self, what, dx, dy, grow=6):
        """Take a real thing away: cover it with the photo from (dx, dy) further on, matched to what is round the hole. For a base, not for every frame."""
        P = self.scene.photo
        p = np.array(smooth(self.scene.points(what)), float)
        m = np.array([p[:, 0].mean(), p[:, 1].mean()])
        d = p - m
        p = m + d * (1 + grow / np.maximum(1, np.hypot(*d.T)))[:, None]
        hole = self.mask(p.tolist(), 1.2, bend=False)
        src = np.stack([map_coordinates(P[..., i], [np.clip(self.Y - .5 + dy, 0, P.shape[0] - 1), np.clip(self.X - .5 + dx, 0, P.shape[1] - 1)], order=1) for i in range(3)], -1)
        out, r = 1 - np.clip(hole * 1.5, 0, 1), 24 * self.v[2]       # the difference round the edge, carried softly across the hole
        w = gaussian_filter(out * (gaussian_filter(hole, r) > .002), r) + 1e-5
        off = np.stack([gaussian_filter((self.im - src)[..., i] * out * (gaussian_filter(hole, r) > .002), r) / w for i in range(3)], -1)
        self.im = self.im * (1 - hole[..., None]) + (src + off) * hole[..., None]

    def say(self, text, x, y, h, w, rot, at, until, seed=0):
        """Brush lettering that pops in on a sound."""
        t = self.t
        if at - .001 <= t < until:
            k, j = pop(t, at, .25) * (1 - ease(t, until - .12, .12)), 2.2 * ring(t, at, 5, 6)

            def go(c):
                with c.at(x, y, max(.05, k)):
                    brush(c, text, 0, 0, h, w, rot=rot + 2 * j, bounce=5, seed=seed)
            self.toon(go)

    def dust(self, x, y, at, d=.45, way=-1, n=5, keep=None):
        q = (self.t - at) / d
        if 0 <= q < 1:
            def go(c):
                for i in range(n):
                    r = (10 + 16 * q) * (1 - q) ** .5 * (1 + .3 * (i % 2))
                    c.oval(x + way * (18 + 46 * i * (.4 + q)), y - 10 - 34 * q * (i % 3), r, r * .75, .93, 4, ink=.35)
            self.toon(go, keep, a=.9)

    def camera(self, z, x, y):
        """Lean in by z on (x, y)."""
        self.zoom = (z, x, y)


class PhotoFilm(Film):
    """shots is [(start, "view", fn(s)), ...]. bases = {"view": fn(s)} changes a view's photograph once, before anything moves: heal, dark, a drink poured in."""
    def __init__(self, name, length, scene, shots, score=None, bases=None, **k):
        self.scene, self.bases = scene if isinstance(scene, Scene) else Scene(scene), bases or {}
        super().__init__(name, length, [(a, (v, fn)) for a, v, fn in shots], score, **k)

    def base(self, view):
        if view not in self.store:
            s = Shot(self.scene, self.scene.views[view])
            if view in self.bases:
                self.bases[view](s)
            self.store[view] = s
        return self.store[view]

    def draw(self, f, ss=2):
        t = f / FPS + 1e-4
        view, fn = [s for a, s in self.shots if t >= a - .001][-1]
        s = Shot(self.scene, self.scene.views[view], t, self.base(view))
        fn(s)
        return finish(s, f, self.store)


def finish(s, f, store):
    """The lean in, a little vignette, and the grain of a small camera."""
    if "vig" not in store:
        store["vig"] = (1.02 - .42 * (((np.arange(W) / W - .5) ** 2)[None] + ((np.arange(H) / H - .55) ** 2)[:, None]))[..., None].astype(np.float32)
    if ("grain", f % 5) not in store:
        store["grain", f % 5] = gaussian_filter(np.random.default_rng(f % 5).standard_normal((H, W)).astype(np.float32), .7)[..., None] * .020
    a, (z, px, py) = np.clip(s.im, 0, 1), s.zoom
    if z > 1.001:
        x, y, k = s.v
        X, Y, w, h = (px - x) * k, (py - y) * k, W / z, H / z
        x0, y0 = min(max(0, X - X / z), W - w), min(max(0, Y - Y / z), H - h)
        a = np.asarray(Image.fromarray((a * 255 + .5).astype(np.uint8)).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)), np.float32) / 255
    a = a * store["vig"] * (1 + .004 * np.random.default_rng(1000 + f).normal()) + store["grain", f % 5]
    return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)


# ---------- making the map ----------
def clean(path, out, most=4000):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if max(im.size) > most:
        im.thumbnail((most, most), Image.LANCZOS)
    Image.fromarray(np.asarray(im)).save(out)                        # only the pixels go across: no place, no time, no phone
    print(out, *im.size)


def grid(path, out, box=None):
    im = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = box or (0, 0, *im.size)
    k = 1500 / max(x1 - x0, y1 - y0)
    im = im.crop((x0, y0, x1, y1)).resize((round((x1 - x0) * k), round((y1 - y0) * k)), Image.LANCZOS)
    d, f = ImageDraw.Draw(im), ImageFont.truetype(FONT, 24)
    step = next(s for s in (10, 20, 50, 100, 200, 500, 1000) if s * k >= 70)
    for v in range(-(-x0 // step) * step, x1, step):
        d.line([((v - x0) * k, 0), ((v - x0) * k, im.height)], fill="#ff2d55"), d.text(((v - x0) * k + 3, 2), str(v), font=f, fill="#fff", stroke_width=3, stroke_fill="#000")
    for v in range(-(-y0 // step) * step, y1, step):
        d.line([(0, (v - y0) * k), (im.width, (v - y0) * k)], fill="#ff2d55"), d.text((3, (v - y0) * k + 2), str(v), font=f, fill="#fff", stroke_width=3, stroke_fill="#000")
    im.save(out)
    print(out, im.size, "a line every", step, "photo pixels")


def snap(photo, pts, reach=12, points=40):
    """Each place on the outline moves across it, in or out, to the strongest edge near by, and neighbours keep together."""
    p = smooth(pts)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([p, p[:1]]), axis=0).T))]
    n = int(min(600, max(60, s[-1] / 4)))
    a = np.linspace(0, s[-1], n, endpoint=False)
    q = np.c_[np.interp(a, s, np.r_[p[:, 0], p[0, 0]]), np.interp(a, s, np.r_[p[:, 1], p[0, 1]])]
    d = np.roll(q, -2, 0) - np.roll(q, 2, 0)
    nrm = np.c_[-d[:, 1], d[:, 0]] / (np.hypot(*d.T)[:, None] + 1e-6)
    off = np.arange(-reach, reach + .01, .5)
    X, Y = q[:, :1] + nrm[:, :1] * off, q[:, 1:] + nrm[:, 1:] * off
    x0, y0 = max(0, int(X.min()) - 8), max(0, int(Y.min()) - 8)
    im = gaussian_filter(photo[y0:int(Y.max()) + 9, x0:int(X.max()) + 9], (1.2, 1.2, 0))
    g = np.stack([map_coordinates(im[..., i], [Y - y0, X - x0], order=1, mode="nearest") for i in range(3)], -1)
    e = np.linalg.norm(np.gradient(g, axis=1), axis=2)
    cost = -e / (np.percentile(e, 98) + 1e-6) + .10 * (off / reach) ** 2
    m, best = len(off), None
    step = np.abs(np.arange(m)[:, None] - np.arange(m)[None])
    move = np.where(step <= 3, .035 * step ** 2, 9.)
    tot, back = cost[0].copy(), []
    for i in list(range(1, n)) + list(range(n)):                     # twice round, so that the ends meet
        c = tot[None] + move
        back.append(c.argmin(1)), (tot := c.min(1) + cost[i])
    k, path = int(tot.argmin()), []
    for b in back[::-1]:
        path.append(k)
        k = int(b[k])
    o = gaussian_filter(off[np.array(path[:n][::-1])], 1.5, mode="wrap")
    r = q + nrm * o[:, None]
    keep = np.linspace(0, n, min(points, n), endpoint=False).astype(int)
    return [[round(float(x), 1), round(float(y), 1)] for x, y in r[keep]], float(np.abs(o).mean())


def check(path, out):
    """Every outline over the photo at twice its size or more, and the same place with a mouse standing behind it."""
    sc = Scene(path)
    tiles, f = [], ImageFont.truetype(FONT, 40)
    for name, pts in sc.outlines.items():
        p = np.array(smooth(pts))
        c, r = (p.min(0) + p.max(0)) / 2, max(np.ptp(p, axis=0)) * .75 + 30
        h = min(2 * r * H / W, sc.h)
        k = max(H / h, W / sc.w, H / sc.h)
        view = (float(np.clip(c[0] - W / k / 2, 0, sc.w - W / k)), float(np.clip(c[1] - H / k / 2, 0, sc.h - H / k)), k)
        a, b = Shot(sc, view), Shot(sc, view)
        a.toon(lambda q: (q.raw(np.vstack([p, p[:1]]), 4 / k * 1.2, .0), q.raw(np.vstack([p, p[:1]]), 2.2 / k, .98)))
        s = np.ptp(p[:, 1]) / 330
        x, y = p[:, 0].max() - 40 * s, p[:, 1].max() - .10 * np.ptp(p[:, 1])
        b.toon(lambda q: toon(q, "mouse", x, y, s, flip=False, near=(-60, -120, 10)), b.behind(name))
        for z, t in ((a, name), (b, f"behind {name}")):
            im = Image.fromarray((np.clip(z.im, 0, 1) * 255).astype(np.uint8)).resize((540, 960), Image.LANCZOS)
            ImageDraw.Draw(im).text((16, 46), t, font=f, fill="#fff", stroke_width=4, stroke_fill="#000", anchor="ls")
            tiles.append(im)
    n = min(4, len(tiles))
    im = Image.new("RGB", (n * 546 + 6, -(-len(tiles) // n) * 966 + 6), "#FBF3E4")
    for i, t in enumerate(tiles):
        im.paste(t, (6 + i % n * 546, 6 + i // n * 966))
    im.save(out)
    print(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["clean"] and len(a) == 3:
        clean(a[1], a[2])
    elif a[:1] == ["grid"] and len(a) in (3, 7):
        grid(a[1], a[2], tuple(int(v) for v in a[3:7]) or None)
    elif a[:1] == ["snap"] and len(a) in (3, 4):
        d = json.loads(Path(a[1]).read_text())
        d["outlines"][a[2]], moved = snap(Scene(a[1]).photo, d["outlines"][a[2]], float(a[3]) if len(a) == 4 else 12)
        Path(a[1]).write_text(json.dumps(d) + "\n")
        print(f"{a[2]} moved {moved:.1f} pixels on average; look at it with check")
    elif a[:1] == ["check"] and len(a) == 3:
        check(a[1], a[2])
    else:
        raise SystemExit(__doc__)
