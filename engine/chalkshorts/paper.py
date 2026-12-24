"""Cut paper: sheets with grain, painted wash, a torn rim, a lit edge and a real cast shadow; laid on a stage one over the other.

A sprite is cut once and then only moved. Everything is seeded, so a frame is the same every time it is drawn.
"""
import hashlib
import math
import sys
import tempfile
import types
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
from scipy.ndimage import gaussian_filter, gaussian_filter1d, zoom
from .canvas import FONT
from .film import Film, workers
from .shapes import smooth

CREAM, INK, TAU = "#FBF3E4", "#1A1626", 2 * math.pi
LIGHT = np.array([-0.6, -0.8])          # the lamp is up and to the left
TS = 2600


def ss(a, b, t):
    """0 before a, 1 after b, softly in between."""
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def back(a, b, t, o=1.3):
    """The same with a little overshoot, for paper that is put down."""
    x = min(1, max(0, (t - a) / (b - a))) - 1
    return 1 + (o + 1) * x ** 3 + o * x ** 2


def _kept(fn):
    """The textures take seconds to make and never change, so they stay in the computer's temporary folder."""
    @lru_cache(None)
    def get():
        p = Path(tempfile.gettempdir()) / f"chalkshorts-{fn.__name__}-1-{np.__version__}.npz"
        try:
            z = np.load(p)
            r = tuple(z[k] for k in z.files)
        except Exception:
            r = fn()
            r = r if isinstance(r, tuple) else (r,)
            t = p.with_name(f"{p.stem}-{id(r)}.npz")
            np.savez(t, *r), t.replace(p)
        return r if len(r) > 1 else r[0]
    get.__name__ = fn.__name__
    return get


def rgb(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


# ---------- textures ----------
def _value_noise(cell, seed, size=TS):
    r = np.random.default_rng(seed)
    n = size // cell + 4
    g = r.random((n, n)).astype(np.float32)
    z = zoom(g, cell, order=3)[:size, :size]
    return (z - z.mean()) / (z.std() + 1e-6)


@_kept
def grain():
    """Light map of a cold-press sheet: tooth, pulp and stray fibres, lit from the lamp."""
    r = np.random.default_rng(7)
    white = r.standard_normal((TS, TS)).astype(np.float32)
    h = np.zeros((TS, TS), np.float32)
    for s, a in ((.8, .7), (1.8, .8), (5, .35)):
        g = gaussian_filter(white, s, mode="wrap")
        h += a * g / g.std()
    surf = cairo.ImageSurface(cairo.FORMAT_A8, TS, TS)
    c = cairo.Context(surf)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(5200):
        x, y, a, l = r.random() * TS, r.random() * TS, r.random() * 6.28, 14 + r.random() * 46
        b = a + r.normal() * .9
        c.set_source_rgba(0, 0, 0, .25 + r.random() * .6)
        c.set_line_width(.7 + r.random() * 1.1)
        c.move_to(x, y)
        c.curve_to(x + math.cos(a) * l * .4, y + math.sin(a) * l * .4,
                   x + math.cos(b) * l * .7, y + math.sin(b) * l * .7,
                   x + math.cos(b) * l, y + math.sin(b) * l)
        c.stroke()
    f = np.ndarray((TS, surf.get_stride()), np.uint8, surf.get_data())[:, :TS].astype(np.float32) / 255
    h += gaussian_filter(f, .7) * 2.6
    gy, gx = np.gradient(h)
    e = gx * LIGHT[0] + gy * LIGHT[1]
    return np.clip(-e / e.std(), -3, 3)


@_kept
def wash():
    """Slow pigment pooling, for the painted look."""
    n = _value_noise(260, 3) * .55 + _value_noise(90, 4) * .35 + _value_noise(28, 5) * .2
    ridge = np.abs(_value_noise(150, 6))
    return n.astype(np.float32), np.exp(-(ridge / .07) ** 2).astype(np.float32)


# ---------- shapes ----------
def path(fn):
    """Points of a path drawn with cairo calls."""
    c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 8, 8))
    c.set_tolerance(.2)
    fn(c)
    return np.array([p[1] for p in c.copy_path_flat() if p[0] in (0, 1)], float)


def circle(x, y, r, ry=None):
    a = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    return np.c_[x + np.cos(a) * r, y + np.sin(a) * (ry or r)]


def strip(line, width):
    """A ribbon along a centre line; width is a number or one per point."""
    p = np.array(line, float)
    d = np.gradient(p, axis=0)
    n = np.c_[-d[:, 1], d[:, 0]] / (np.linalg.norm(d, axis=1)[:, None] + 1e-6)
    w = (np.ones(len(p)) * width)[:, None] / 2
    return np.vstack([p + n * w, (p - n * w)[::-1]])


def bez(b, n=60):
    b = np.asarray(b, float)
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * b[0] + 3 * (1 - t) ** 2 * t * b[1] + 3 * (1 - t) * t * t * b[2] + t ** 3 * b[3]


box = lambda x, y, w, h: [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


# ---------- paper ----------
def _tear(pts, amp, grow, seed):
    q = np.vstack([pts, pts[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    keep = np.r_[True, np.diff(s) > 1e-6]
    q, s = q[keep], s[keep]
    n = max(12, int(s[-1] / 2.5))
    u = np.linspace(0, s[-1], n, endpoint=False)
    p = np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    nrm = np.c_[d[:, 1], -d[:, 0]] / (np.linalg.norm(d, axis=1)[:, None] + 1e-6)
    x, y = p.T
    if np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) < 0:
        nrm = -nrm
    r = np.random.default_rng(seed)
    k = np.zeros(n)
    for sig, a in ((1, .5), (4, .8), (16, 1.0)):
        g = gaussian_filter1d(r.standard_normal(n), min(sig, n / 10), mode="wrap")
        g -= g.mean()                               # a short outline is nearly flat at the wide scale
        k += a * g / max(g.std(), 1e-3)
    k /= 1.4
    return p + nrm * (grow * (1 + .45 * np.clip(k, -2, 2)) + (k * amp if not grow else 0))[:, None]


def _fill(size, pts):
    w, h = size
    s = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
    c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.fill()
    return np.ndarray((h, s.get_stride()), np.uint8, s.get_data())[:, :w].astype(np.float32) / 255


def sheet(size, pts, color, color2=None, seed=0, tear=1.2, rim=0, tooth=.034, pool=.35, edge=.16, fade=None):
    """One piece of paper. rim is the width of the white torn core; fade=(colour, y0, y1) paints a gradient."""
    w, h = size
    body = _tear(np.asarray(pts, float), tear, 0, seed)
    m = _fill(size, body)
    full = np.maximum(m, _fill(size, _tear(body, 0, rim, seed + 1))) if rim else m
    r = np.random.default_rng(seed + 99)
    oy, ox = r.integers(0, max(1, TS - h)), r.integers(0, max(1, TS - w))
    g = grain()[oy:oy + h, ox:ox + w]
    pig, line = (a[oy:oy + h, ox:ox + w] for a in wash())
    a, b = rgb(color), rgb(color2 or color)
    k = np.clip(.5 + pig * pool, 0, 1)[..., None]
    col = a * (1 - k) + b * k
    if fade:
        t = np.clip((np.arange(h) - fade[1]) / (fade[2] - fade[1]), 0, 1)[:, None, None].astype(np.float32)
        col = col * (1 - t) + (rgb(fade[0]) * (.94 + .12 * k)) * t
    col = col * (1 - line[..., None] * .012)
    col = col * m[..., None] + rgb(CREAM) * (1 - m[..., None])
    lum = 1 + g * tooth
    soft = gaussian_filter(full, 2.2)               # the cut edge catches the lamp
    gy, gx = np.gradient(soft)
    lum += np.clip(gx * -LIGHT[0] + gy * -LIGHT[1], -.3, .3) * -edge * -6
    col = np.clip(col * lum[..., None], 0, 1)
    return np.dstack([col * full[..., None], full]).astype(np.float32)


def stamp(size, polys, c1, c2, seed, tooth=.034):
    """Many small pieces at once: windows, bricks, snow caps."""
    w, h = size
    s = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
    c = cairo.Context(s)
    r = np.random.default_rng(seed)
    for p in polys:
        p = np.asarray(p, float) + r.normal(size=(len(p), 2)) * .9
        c.move_to(*p[0])
        for q in p[1:]:
            c.line_to(*q)
        c.close_path()
        c.fill()
    m = np.ndarray((h, s.get_stride()), np.uint8, s.get_data())[:, :w].astype(np.float32) / 255
    g, k = grain()[:h, :w], np.clip(.5 + wash()[0][:h, :w] * .35, 0, 1)[..., None]
    e = gaussian_filter(m, 1.6)
    gy, gx = np.gradient(e)
    col = np.clip((rgb(c1) * (1 - k) + rgb(c2) * k) * (1 + g * tooth + np.clip(gx * -LIGHT[0] + gy * -LIGHT[1], -.3, .3) * .9)[..., None], 0, 1)
    return np.dstack([col * m[..., None], m]).astype(np.float32)


def over(dst, src, shadow=(5, 4, .35)):
    """Lay src on dst (same size). shadow = (offset, blur, strength), only where dst has paper."""
    if shadow:
        dst[..., :3] *= (1 - cast(src[..., 3], *shadow))[..., None]
    a = src[..., 3:]
    dst *= 1 - a
    dst += src
    return dst


def cast(alpha, off, blur, k):
    q = 4 if blur >= 8 else 2
    small = alpha[::q, ::q]
    s = gaussian_filter(small, blur / q)
    dx, dy = int(round(off * .55 / q)), int(round(off / q))
    s = np.pad(s, ((max(dy, 0), 0), (max(dx, 0), 0)), mode="edge")[:small.shape[0], :small.shape[1]]
    h, w = alpha.shape
    if q > 1:
        s = np.asarray(Image.fromarray(s).resize((w, h), Image.BILINEAR))
    return s * k


def pil(sprite):
    """RGBX, not RGBA: the colour is already multiplied by the alpha and Pillow would do it again."""
    return Image.frombuffer("RGBX", sprite.shape[1::-1], (np.clip(sprite, 0, 1) * 255 + .5).astype(np.uint8).tobytes(), "raw", "RGBX", 0, 1)


def letters(text, font, size, color, rim=0, rim_color=CREAM, seed=0):
    """A word cut from paper. Returns (sprite, width); the anchor is (pad + width / 2, baseline)."""
    f = ImageFont.truetype(font, size)
    pad = size // 2
    w, h = int(f.getlength(text)) + pad * 2, int(size * 1.9)
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).text((pad, int(size * 1.25)), text, font=f, fill=255, anchor="ls")
    m = np.asarray(im, np.float32) / 255
    m = np.clip((gaussian_filter(m, 1.1) - .36) * 3.2, 0, 1)          # a knife rounds the serifs
    full = np.clip((gaussian_filter(m, rim * .55) - .06) * 9, 0, 1) if rim else m
    full = np.maximum(full, m)
    r = np.random.default_rng(seed)
    oy, ox = r.integers(0, TS - h), r.integers(0, max(1, TS - w))
    col = rgb(color) * m[..., None] + rgb(rim_color) * (1 - m[..., None])
    gy, gx = np.gradient(gaussian_filter(m, 1.4) + gaussian_filter(full, 1.6))
    lum = 1 + grain()[oy:oy + h, ox:ox + w] * .03 + np.clip(gx * -LIGHT[0] + gy * -LIGHT[1], -.3, .3) * .7
    col = np.clip(col * lum[..., None], 0, 1)
    return pil(np.dstack([col * full[..., None], full]).astype(np.float32)), (pad + (w - 2 * pad) / 2, int(size * 1.25))


class Cut:
    """A character being glued together: add() a shape, line(), eyes(), glue() another sprite, done()."""

    def __init__(self, w, h):
        self.size, self.g, self.n = (w, h), np.zeros((h, w, 4), np.float32), 0

    def add(self, pts, a, b=None, sh=(4, 5, .35), **k):
        self.n += 1
        over(self.g, sheet(self.size, pts, a, b or a, 700 + self.n * 3 + self.size[0], **{"tear": .9, **k}), sh)
        return self

    def line(self, pts, w, c, **k):
        return self.add(strip(np.array(pts, float), w), c, **{"sh": (1, 1, .2), "tear": .3, **k})

    def eyes(self, spots, r, mode):
        for x, y in spots:
            if mode == "shut":
                t = np.linspace(-1, 1, 24)
                self.line(np.c_[x + t * r * 1.35, y + 2 - r * .75 * (1 - t * t)], r * .5, INK)
            elif mode == "strain":                                   # squeezed shut, > <
                q = 1 if x < sum(p[0] for p in spots) / len(spots) else -1
                self.line([(x - q * r * 1.1, y - r), (x + q * r * .9, y), (x - q * r * 1.1, y + r)], r * .5, INK)
            elif mode == "wow":
                self.add(circle(x, y, r * 1.75), CREAM, sh=(1, 2, .3), tear=.4).add(circle(x, y, r * .6), INK, sh=None, tear=.2)
            else:
                self.add(circle(x, y, r, r * 1.18), INK, sh=(1, 1, .2), tear=.3).add(circle(x - r * .3, y - r * .42, r * .34), "#FFFFFF", sh=None, tear=.1)
        return self

    def glue(self, img, dx, dy, scale=1, sh=(4, 5, .35)):
        w, h = self.size
        o = np.asarray(img.transform((w, h), Image.AFFINE, (1 / scale, 0, -dx / scale, 0, 1 / scale, -dy / scale), Image.BICUBIC), np.float32) / 255
        over(self.g, o, sh)
        return self

    def done(self):
        return pil(self.g)


# ---------- the stage ----------
class Stage:
    """The frame. put() lays a sprite with its shadow falling on whatever is already there."""

    def __init__(self, zoom=0.0, pan=(0, 0), focus=None, size=(1080, 1920)):
        self.w, self.h = size
        self.px = np.zeros((self.h, self.w, 4), np.float32)
        self.z, self.pan, self.f = zoom, pan, focus or (self.w / 2, self.h / 2)

    def put(self, img, x, y, anchor, rot=0, scale=1, depth=.5, shadow=(10, 12, .38), sx=1, blur=0, tint=None, op=1, glow=False):
        """anchor is the sprite point that lands on (x, y); rot in degrees; depth 0 far .. 1 near; op is opacity;
        glow adds the piece as light instead of laying it as paper."""
        cam = 1 + self.z * (.25 + depth)
        X = self.f[0] + (x - self.f[0]) * cam - self.pan[0] * depth
        Y = self.f[1] + (y - self.f[1]) * cam - self.pan[1] * depth
        s = scale * cam
        if s < .01 or op <= 0:
            return
        a = math.radians(rot)
        # only the part of the frame this piece and its shadow can touch
        cx = np.array([0, img.width, 0, img.width]) - anchor[0]
        cy = np.array([0, 0, img.height, img.height]) - anchor[1]
        px = X + s * (cx * sx * math.cos(a) - cy * math.sin(a))
        py = Y + s * (cx * sx * math.sin(a) + cy * math.cos(a))
        m = 4 + 4 * blur + (shadow[0] * s + 4 * shadow[1] * s if shadow else 0)
        x0, y0 = max(0, int((px.min() - m) // 4 * 4)), max(0, int((py.min() - m) // 4 * 4))
        x1, y1 = min(self.w, int(px.max() + m) + 1), min(self.h, int(py.max() + m) + 1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        X, Y = X - x0, Y - y0
        ca, sa = math.cos(a) / s, math.sin(a) / s
        t = (ca / sx, sa / sx, anchor[0] - (ca * X + sa * Y) / sx, -sa, ca, anchor[1] + sa * X - ca * Y)
        out = np.asarray(img.transform((x1 - x0, y1 - y0), Image.AFFINE, t, Image.BICUBIC), np.float32) / 255
        if blur:
            out = gaussian_filter(out, (blur, blur, 0))
        if tint:
            c, k = tint
            out = out.copy()
            out[..., :3] = out[..., :3] * (1 - k) + rgb(c) * out[..., 3:] * k
        if op < 1:
            out = out * op
        px = self.px[y0:y1, x0:x1]
        if glow:
            px[..., :3] += out[..., :3] * (1 - px[..., :3])
            return
        if shadow:
            o, b, k = shadow
            sh = np.maximum(cast(out[..., 3], o * s, b * s, k), cast(out[..., 3], 3 * s, 3 * s, k * .9))
            px[..., :3] *= (1 - sh)[..., None]
        px *= 1 - out[..., 3:]
        px += out

    def image(self, vignette=.16):
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        d = ((xx / self.w - .46) ** 2 + (yy / self.h - .42) ** 2)
        v = 1.03 - vignette * np.clip(d * 2.2, 0, 1)
        return Image.fromarray((np.clip(self.px[..., :3] * v[..., None], 0, 1) * 255 + .5).astype(np.uint8))


# ---------- pieces, cut once ----------
def _mark(o, seen, home):
    """What a piece is made by, all the way down, so that a changed drawing is cut again and nothing else is."""
    if isinstance(o, types.CodeType):
        return (o.co_code.hex(), tuple(_mark(c, seen, home) for c in o.co_consts), o.co_names)
    if isinstance(o, types.FunctionType):
        if id(o) in seen:
            return o.__name__
        seen.add(id(o))
        names, todo = set(), [o.__code__]
        while todo:
            c = todo.pop()
            names |= set(c.co_names)
            todo += [k for k in c.co_consts if isinstance(k, types.CodeType)]
        used = [(n, o.__globals__[n]) for n in sorted(names) if n in o.__globals__]
        cells = [c.cell_contents for c in o.__closure__ or () if c.cell_contents is not o]
        return (_mark(o.__code__, seen, home), _mark(o.__defaults__, seen, home), [_mark(c, seen, home) for c in cells], [(n, _mark(v, seen, home)) for n, v in used])
    if isinstance(o, type) and o.__module__.split(".")[0] in home:
        return [(k, _mark(v, seen, home)) for k, v in sorted(vars(o).items()) if isinstance(v, types.FunctionType)]
    if isinstance(o, np.ndarray):
        return hashlib.sha1(o.tobytes()).hexdigest()
    if isinstance(o, dict):
        return [(str(k), _mark(v, seen, home)) for k, v in o.items()] if len(o) < 40 else len(o)
    if isinstance(o, (list, tuple)):
        return [_mark(v, seen, home) for v in o]
    return repr(o) if isinstance(o, (int, float, str, bytes, bool, type(None))) else getattr(o, "__name__", type(o).__name__)


class Pieces(dict):
    """name: sprite. Cut when first asked for, or all together by ready(); kept in the film's out/.cut."""
    def __init__(self, cuts, folder):
        super().__init__()
        self.cuts, self.folder, self.keys_ = cuts, folder, {}

    def key(self, n):
        if n not in self.keys_:
            fn = self.cuts[n]
            home = {"chalkshorts", (getattr(fn, "__module__", "") or "").split(".")[0], "film", "sets", "__main__"}
            self.keys_[n] = hashlib.sha1(repr((sys.version_info[:2], np.__version__, _mark(fn, set(), home))).encode()).hexdigest()[:16]
        return self.keys_[n]

    def path(self, n):
        return self.folder / f"{n}.{self.key(n)}.png"

    def cut(self, n):
        r = self.cuts[n]()
        im, at = r if isinstance(r, tuple) else (r, None)
        info = PngImagePlugin.PngInfo()
        if at:
            info.add_text("anchor", f"{float(at[0])!r} {float(at[1])!r}")
        self.folder.mkdir(parents=True, exist_ok=True)
        t = self.folder / f".{n}.{id(im)}.tmp"
        Image.frombytes("RGBA", im.size, im.tobytes()).save(t, "PNG", pnginfo=info, compress_level=1), t.replace(self.path(n))
        return n

    def __missing__(self, n):
        if n not in self.cuts:
            raise KeyError(f"there is no piece called {n!r}")
        if not self.path(n).exists():
            self.cut(n)
        im = Image.open(self.path(n))
        at = im.info.get("anchor")
        im = Image.frombytes("RGBX", im.size, im.tobytes())
        self[n] = (im, tuple(float(v) for v in at.split())) if at else im
        return self[n]

    def ready(self):
        """Cut what is not cut yet, a few at a time, and take out everything that is no longer used."""
        todo = [n for n in self.cuts if n not in self and not self.path(n).exists()]
        if todo:
            grain(), wash()
            global _cutting
            _cutting = self
            with get_context("fork").Pool(workers()) as pool:
                for k, _ in enumerate(pool.imap_unordered(_cut, todo), 1):
                    if k % 25 == 0 or k == len(todo):
                        print(f"cut {k} of {len(todo)} pieces", flush=True)
            now = {self.path(n).name for n in self.cuts}
            for p in self.folder.glob("*.png"):
                if p.name not in now:
                    p.unlink()
        for n in self.cuts:
            self[n]


_cutting = None


def _cut(n):
    return _cutting.cut(n)


# ---------- a film ----------
class Page:
    """One frame being laid out: p.sec is film time, p.P the pieces, p.S the stage."""
    def __init__(self, film, sec, f):
        self.film, self.S, self.P, self.sec, self.f = film, Stage(size=film.size), film.pieces, sec, f
        self.r, self.bar = np.random.default_rng(900 + f), sec / film.bar

    def s(self, k, ph=0):
        """A slow sway, k times a bar."""
        return math.sin(TAU * (k * self.bar + ph))

    def j(self, a=.6):
        """A hand that nudged the paper between two pictures."""
        return self.r.normal() * a

    def look(self, c, wx, sx=540, wy=1500, sy=1500):
        """The camera: c times larger, with the world's (wx, wy) at (sx, sy) on the page."""
        self.S.z, self.S.f, self.S.pan = c - 1, (0, 0), ((wx * c - sx) / .75, (wy * c - sy) / .75)

    def put(self, n, x, y, anchor=None, depth=.75, **k):
        """Lay piece n with its anchor (its middle, unless given) at (x, y). rot, scale, sx, tint=(colour, amount), op, blur, shadow=(offset, blur, strength) or None."""
        im = self.P[n]
        im = im[0] if isinstance(im, tuple) else im
        self.S.put(im, x, y, anchor or (im.width / 2, im.height / 2), depth=depth, **k)

    def bg(self, n, x, y, anchor=None, **k):
        """The same, but the camera does not move it: sky, stars, falling snow."""
        keep = self.S.z, self.S.pan
        self.S.z, self.S.pan = 0, (0, 0)
        self.put(n, x, y, anchor, depth=0, **k)
        self.S.z, self.S.pan = keep

    def words(self, words):
        self.S.z, self.S.pan = 0, (0, 0)
        for i, (_, a, b, x, y, *_) in enumerate(words):
            t = (round(a * self.film.fps) - 1) / self.film.fps
            leave = 1 - ss(b - .16, b, self.sec) if b else 1
            q = back(t, t + .35, self.sec, 1.7) * leave
            if q > .02 and leave > .5:
                im, anchor = self.P[f"t{i}"]
                self.S.put(im, x + self.j(.4), y + 22 * (1 - min(q, 1)) + self.j(.4), anchor, scale=q, rot=(-1) ** i * .8 - 5 * (1 - min(q, 1)), depth=0, shadow=(7, 7, .4))


class PaperFilm(Film):
    """shots is [(start, fn(p)), ...]; cuts is {"name": fn that returns a sprite}. words is [(text, from, to or None, x, y, size, colour, rim, rim colour), ...].
    Eight pictures a second, as paper is moved by hand."""
    def __init__(self, name, length, shots, cuts, score=None, words=(), fps=8, bar=2.4, vignette=.14, word_seed=1200, **k):
        super().__init__(name, length, shots, score, fps=fps, **k)
        self.words, self.bar, self.vignette = list(words), bar, vignette
        cuts = dict(cuts, **{f"t{i}": (lambda w=w, i=i: letters(w[0], FONT, *w[5:9], seed=word_seed + i)) for i, w in enumerate(self.words)})
        self.pieces = Pieces(cuts, self.out / ".cut")

    def draw(self, f, ss=None):
        sec = f / self.fps
        p = Page(self, sec, f)
        [fn for a, fn in self.shots if sec >= a - .001][-1](p)
        if self.words:
            p.words(self.words)
        return np.asarray(p.S.image(self.vignette))

    def before(self):
        self.pieces.ready()

    def finish_sound(self, y, path):
        from .sound import level
        level(y, path, loop=self.loop)
