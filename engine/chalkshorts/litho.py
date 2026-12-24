"""Cheap colour printing, and a shelf to stand it on. A label is drawn once as amounts of yellow, red and blue ink plus a black key plate; print_() lays each plate on card a
little out of line, with dots for the half tones. Give a label other inks and everything on it is reprinted in them.
"""
import functools
import math
from pathlib import Path
import cairo
import numpy as np
import uharfbuzz as hb
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, shift as nshift, zoom
from .film import Film

LW, LH = 700, 1000                                                   # a label, in its own units
W, H, Q = 1080, 1920, 1                                              # the frame, and how much finer it is drawn than shown
FONTS = {"hindi": "hind-bold.ttf", "slab": "zilla-slab-bold.ttf"}


def rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def closed(p, n=18):
    p = np.array(p, float); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out)


def opened(p, n=18):
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [p[-1:]])


def ell(x, y, rx, ry=None, rot=0, n=72):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); ry = ry or rx; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    u, v = np.cos(a) * rx, np.sin(a) * ry
    return np.c_[x + u * c - v * s, y + u * s + v * c]


def normals(p, loop):
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if loop else np.gradient(p, axis=0)
    n = np.c_[d[:, 1], -d[:, 0]] / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
    if loop:
        x, y = p.T
        if np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) < 0: n = -n
    return n


def ribbon(p, w):
    """Band along an open line; w a number or one per control point spread over it."""
    n = normals(p, False); w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(w)), np.atleast_1d(w))[:, None] / 2
    return np.vstack([p + n * w, (p - n * w)[::-1]])


# ---------- the label ----------
class Label:
    """Two surfaces: colour amounts in r, g, b = yellow, red, blue; black in alpha."""
    def __init__(self, S=2.4, w=LW, h=LH):
        self.S, self.w, self.h = S, w, h; self.W, self.H = round(w * S), round(h * S)
        self.cs = cairo.ImageSurface(cairo.FORMAT_RGB24, self.W, self.H); self.ks = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W, self.H)
        self.c, self.k = cairo.Context(self.cs), cairo.Context(self.ks); self.hole = False; self.plates = "ck"
        for x in (self.c, self.k): x.scale(S, S)
        self.c.set_antialias(cairo.ANTIALIAS_NONE)
    @staticmethod
    def _path(x, p):
        x.move_to(*p[0]); [x.line_to(*q) for q in p[1:]]; x.close_path()
    def flat(self, p, col):
        """col: (yellow, red, blue) amounts, or 'K' for solid black. Whatever was printed there before is cleared."""
        if self.hole == "edge":                                                            # first pass of an empty shape: its fat black contour
            self._path(self.k, p); self.k.set_source_rgba(0, 0, 0, 1); self.k.set_line_width(20); self.k.set_line_join(cairo.LINE_JOIN_ROUND); self.k.stroke_preserve(); self.k.fill(); return
        if self.hole: col = (0, 0, 0)
        if col == "K":
            if "k" in self.plates: self._path(self.k, p); self.k.set_source_rgba(0, 0, 0, 1); self.k.fill()
            return
        if "c" in self.plates: self._path(self.c, p); self.c.set_source_rgb(*col); self.c.fill()
        if "k" in self.plates: self._path(self.k, p); self.k.set_operator(cairo.OPERATOR_CLEAR); self.k.fill(); self.k.set_operator(cairo.OPERATOR_OVER)
    def outline(self, p, w):
        if self.hole or "k" not in self.plates: return
        n = normals(p, True); q = (w * (.62 + .5 * np.clip(n @ np.array([.55, .83]), -.3, 1)))[:, None]; k = self.k
        k.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); self._path(k, p + n * q * .5); self._path(k, p - n * q * .5); k.set_source_rgba(0, 0, 0, 1); k.fill(); k.set_fill_rule(cairo.FILL_RULE_WINDING)
    def shape(self, p, col, w=8, curve=True, inside=None):
        p = closed(p) if curve and len(p) < 60 else np.array(p, float); self.flat(p, col)
        if inside and not self.hole:
            for x in (self.c, self.k): x.save(); self._path(x, p); x.clip()
            inside()
            for x in (self.c, self.k): x.restore()
        if w: self.outline(p, w)
        return p
    def band(self, p, w, col, lw=8, inside=None): return self.shape(ribbon(opened(p), w), col, lw, False, inside)
    def line(self, p, w, col="K"):
        """A brush stroke; w may be a list, thick and thin."""
        if not self.hole: self.flat(ribbon(opened(p), w), col)
    def rect(self, x, y, w, h, col): self.flat([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], col)
    def at(self, x, y, rot=0, s=1, sx=1):
        L = self
        class G:
            def __enter__(g):
                for q in (L.c, L.k): q.save(); q.translate(x, y); q.rotate(math.radians(rot)); q.scale(s * sx, s)
            def __exit__(g, *_): L.c.restore(); L.k.restore()
        return G()
    def word(self, text, x, y, size, col, font="hindi", edge=0, spread=0, stretch=1.):
        """Lettering centred on x, y, in any script the font has; edge adds a black surround. font is "hindi" or "slab", or the path of a font file."""
        a = lettering(text, size * self.S, font, spread * self.S); a = a.resize((max(1, round(a.width * stretch)), a.height), Image.LANCZOS); m = np.asarray(a, np.float32) / 255; pad = int(edge * self.S) + 4; m = np.pad(m, pad); h, w = m.shape
        def lay(ctx, mask, src, op=cairo.OPERATOR_OVER):
            st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w); buf = np.zeros((h, st), np.uint8); buf[:, :w] = (mask * 255).astype(np.uint8); s = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_A8, w, h, st)
            ctx.save(); ctx.translate(x, y); ctx.scale(1 / self.S, 1 / self.S); ctx.set_source_rgba(*src); ctx.set_operator(op); ctx.mask_surface(s, -w / 2, -h / 2); ctx.restore()
        hard = (m > .5).astype(float)
        if edge:
            lay(self.k, np.clip(edge * self.S - edt(m <= .5) + .5, 0, 1), (0, 0, 0, 1))
        if col == "K": lay(self.k, m, (0, 0, 0, 1)); return
        lay(self.c, hard, (*col, 1)); lay(self.k, m, (0, 0, 0, 1), cairo.OPERATOR_DEST_OUT)
    def amounts(self):
        g = lambda s: np.ndarray((self.H, self.W, 4), np.uint8, s.get_data()).astype(np.float32) / 255
        self.cs.flush(); self.ks.flush(); c, k = g(self.cs), g(self.ks); return c[..., 2], c[..., 1], c[..., 0], k[..., 3]


@functools.lru_cache(8)
def _face(font):
    f = hb.Font(hb.Face(hb.Blob.from_file_path(str(Path(__file__).with_name("fonts") / FONTS.get(font, font)))))
    return f, f.face.upem


@functools.lru_cache(256)
def lettering(text, px, font, spread=0):
    """A word as a mask. HarfBuzz joins the letters, which Hindi needs, and the outlines are filled here, so nothing has to be installed for it."""
    f, upem = _face(font)
    k = px / upem
    b = hb.Buffer()
    b.add_str(text), b.guess_segment_properties(), hb.shape(f, b)
    w, h = int(sum(p.x_advance for p in b.glyph_positions) * k + abs(spread) * len(text) + 2 * px), int(px * 2.6)
    s = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
    c = cairo.Context(s)
    c.translate(px, px * 1.7), c.scale(k, -k), c.set_antialias(cairo.ANTIALIAS_BEST)
    d = hb.DrawFuncs()
    at = [0, 0]

    def quad(x1, y1, x, y, _):
        x0, y0 = c.get_current_point()
        c.curve_to(x0 + 2 / 3 * (x1 - x0), y0 + 2 / 3 * (y1 - y0), x + 2 / 3 * (x1 - x), y + 2 / 3 * (y1 - y), x, y)
    d.set_move_to_func(lambda x, y, _: c.move_to(x, y)), d.set_line_to_func(lambda x, y, _: c.line_to(x, y)), d.set_quadratic_to_func(quad)
    d.set_cubic_to_func(lambda a, b, e, g, x, y, _: c.curve_to(a, b, e, g, x, y)), d.set_close_path_func(lambda _: c.close_path())
    for g, p in zip(b.glyph_infos, b.glyph_positions):
        c.save(), c.translate(at[0] + p.x_offset, at[1] + p.y_offset)
        f.draw_glyph(g.codepoint, d, None)
        c.restore()
        at = [at[0] + p.x_advance + spread / k, at[1] + p.y_advance]
    c.fill(), s.flush()
    im = Image.fromarray(np.ndarray((h, s.get_stride()), np.uint8, s.get_data())[:, :w].copy())
    return im.crop(im.getbbox())


# ---------- the press ----------
def blur(a, s):
    """A gaussian; wide ones are done small, where nobody can tell."""
    if s < 8: return gaussian_filter(a, s)
    d = 4; h, w = a.shape; p = np.pad(a, ((0, -h % d), (0, -w % d)), mode="edge"); q = gaussian_filter(p.reshape(p.shape[0] // d, d, p.shape[1] // d, d).mean((1, 3)), s / d); return zoom(q, d, order=1, grid_mode=True, mode="nearest")[:h, :w]
@functools.lru_cache(24)
def grain(seed, h, w, S):
    r = np.random.default_rng(seed); n = lambda s: (lambda g: g / g.std())(gaussian_filter(r.standard_normal((h, w)).astype(np.float32), s)); return n(.9 * S), n(26 * S)
@functools.lru_cache(24)
def screen(h, w, pitch, ang):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); t = math.radians(ang); u, v = (x * math.cos(t) + y * math.sin(t)) * 2 * np.pi / pitch, (-x * math.sin(t) + y * math.cos(t)) * 2 * np.pi / pitch; return np.clip(.5 + .25 * (np.cos(u) + np.cos(v)), .02, .98).astype(np.float32)
def halftone(a, pitch, ang):
    """Solid stays solid, paper stays paper, tints turn into dots."""
    thr = screen(*a.shape, pitch, ang); return np.where((a > .04) & (a < .96), (a > thr).astype(np.float32), (a >= .96).astype(np.float32))

INKS = dict(y="#F8B81C", r="#DE3426", b="#1E8590", k="#1C181D", paper="#F2E4C4")
def print_(L, inks=INKS, seed=1, off=((-3.2, 2.2), (3.4, -2.4), (2.2, 3.4)), pitch=6.8, wear=1., amounts=None):
    """off: how far the yellow, red and blue plates sit out of line, in label units."""
    y, d, b, k = amounts or L.amounts(); S = L.S; h, w = k.shape; im = np.ones((h, w, 3), np.float32) * np.array(rgb(inks["paper"]), np.float32)
    fibre, blot = grain(seed, h, w, S); im *= (1 + .013 * fibre + .016 * blot)[..., None]
    for a, key, ang, o in ((y, "y", 0, off[0]), (d, "r", 15, off[1]), (b, "b", 50, off[2]), (k, "k", 45, (0, 0))):
        if key != "k": a = halftone(a, pitch * S, ang); a = nshift(a, (o[1] * S, o[0] * S), order=1, mode="nearest")
        a = gaussian_filter(a, .75 * S); a = np.clip((a - .5) * 3.2 + .5 + .1 * fibre, 0, 1)                      # ink spreads and rounds corners
        a = a * np.clip(1.0 - .16 * np.clip(fibre * .7 + blot * .5 - .5, 0, 2) * wear, 0, 1)                    # dry patches
        c = np.array(rgb(inks[key]), np.float32); im *= 1 - a[..., None] * (1 - c * (1 if key != "k" else 1))
    # rubbed edges and a crease
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / S; rub = np.clip(1 - e / (5 + 5 * np.clip(blot + .5 * fibre, -.8, 2)), 0, 1) * wear
    im = im * (1 - .75 * rub[..., None]) + np.array(rgb("#EADBB8"), np.float32) * .75 * rub[..., None]
    return np.clip(im, 0, 1)


# ---------- the shelf ----------
@functools.lru_cache(40)
def noise(s, seed, w=W * Q, h=H * Q):
    d = 4 if np.min(s) > 6 else 1; g = gaussian_filter(np.random.default_rng(seed).standard_normal((h // d, w // d)).astype(np.float32), np.array(s) / d); g /= g.std(); return zoom(g, d, order=1) if d > 1 else g
def wall(seed=3):
    """Tongue-and-groove boards under old turquoise paint, chipped to the wood."""
    y, x = np.mgrid[0:H * Q, 0:W * Q].astype(np.float32) / Q; grain = noise((50, 1.2), seed); big = noise((60, 60), seed + 1); chip = noise((9, 5), seed + 2) + .35 * grain
    im = np.array(rgb("#2F8C88"), np.float32) * (1 + .045 * grain + .06 * big)[..., None]; m = np.clip((chip - 2.25) * 5, 0, 1)[..., None]; im = im * (1 - m) + np.array(rgb("#7A5236"), np.float32) * (1 + .1 * grain)[..., None] * m
    g = np.abs((x + 70) % 216 - 108); im *= (1 - .6 * np.exp(-((108 - g) / 2.6) ** 2) + .16 * np.exp(-((108 - g - 7) / 3) ** 2))[..., None]; return im

class Scene:
    def __init__(s, bg): s.im = bg
    def layer(s, f):
        q = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * Q, H * Q); c = cairo.Context(q); c.scale(Q, Q); f(c); a = np.ndarray((H * Q, W * Q, 4), np.uint8, q.get_data()).astype(np.float32) / 255; return a[..., [2, 1, 0, 3]]
    def over(s, a): s.im = s.im * (1 - a[..., 3:]) + a[..., :3]
    def shade(s, a, soft, dx, dy, k): s.im = s.im * (1 - k * nshift(blur(a[..., 3], soft * Q), (dy * Q, dx * Q), order=1)[..., None] * np.array([1, .96, .86], np.float32))

def poly(c, p, col): c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.set_source_rgb(*rgb(col)); c.fill()
def plank(S, y, seed, top=64, face=40):
    """A shelf seen from a little above: boxes stand at y."""
    S.shade(S.layer(lambda c: poly(c, [(0, y + 20), (W, y + 20), (W, y + top + face), (0, y + top + face)], "#000000")), 16, 0, 26, .6)
    a = S.layer(lambda c: (poly(c, [(0, y - top + 34), (W, y - top + 34), (W, y + 34), (0, y + 34)], "#57ABA2"), poly(c, [(0, y + 34), (W, y + 34), (W, y + 34 + face), (0, y + 34 + face)], "#23716F"), poly(c, [(0, y + 32), (W, y + 32), (W, y + 37), (0, y + 37)], "#8FD0C4")))
    g = noise((1.2, 60), seed); ch = np.clip((noise((4, 11), seed + 1) + .3 * g - 2) * 5, 0, 1)[..., None]; a[..., :3] *= (1 + .05 * g)[..., None]; a[..., :3] = a[..., :3] * (1 - ch) + np.array(rgb("#8A5F3E"), np.float32) * ch * a[..., 3:]; S.over(a)
def box(S, art, x, y, w, rot=0, d=(.115, .062)):
    """A matchbox on end: printed face, striker down the side, the drawer showing on top."""
    h = w * LH / LW; dx, dy = w * d[0], w * d[1]; A = np.zeros((*art.shape[:2], 4), np.uint8); A[..., :3] = (art[..., ::-1] * 255).astype(np.uint8); A[..., 3] = 255; A = np.ascontiguousarray(A); sf = cairo.ImageSurface.create_for_data(A, cairo.FORMAT_ARGB32, A.shape[1], A.shape[0])
    def draw(c):
        c.translate(x + w / 2, y); c.rotate(math.radians(rot)); c.translate(-w / 2, -h)
        poly(c, [(w - 1, 0), (w + dx, -dy), (w + dx, h - dy), (w - 1, h)], "#5B3024")
        n = int(h / 9)
        for i in range(n):                                                                  # striker grit
            for j in range(4): u = (j + .5 + .5 * (i % 2)) / 4.5; c.arc(w + dx * u, h * (i + .5) / n - dy * u, 1.5, 0, 7); c.set_source_rgb(*rgb("#83493A")); c.fill()
        poly(c, [(w - 1, 0), (w + dx * .13, -dy * .13), (w + dx * .13, h - dy * .13), (w - 1, h)], "#DCCBA2"); poly(c, [(w + dx * .87, -dy * .87), (w + dx, -dy), (w + dx, h - dy), (w + dx * .87, h - dy * .87)], "#BBA880")
        poly(c, [(0, 0), (dx, -dy), (w + dx, -dy), (w, 0)], "#E6D7B0"); poly(c, [(w * .03 + dx * .16, -dy * .16), (w * .03 + dx * .84, -dy * .84), (w * .97 + dx * .84, -dy * .84), (w * .97 + dx * .16, -dy * .16)], "#4A63A0")
        c.save(); c.scale(w / A.shape[1], h / A.shape[0]); c.set_source_surface(sf); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
        c.move_to(w, 0); c.line_to(w, h); c.set_line_width(1.6); c.set_source_rgba(1, .97, .88, .6); c.stroke()
    a = S.layer(draw); S.shade(a, 20, 24, 12, .5); S.shade(S.layer(lambda c: poly(c, [(x + 2, y - 8), (x + w + dx, y - dy - 4), (x + w + dx + 22, y + 6), (x + 6, y + 9)], "#000000")), 5, 2, 3, .85); S.over(a)
def match_(S, x, y, rot, l=300, k=1.):
    def d(c):
        c.translate(x, y); c.rotate(math.radians(rot)); t = 13 * k
        poly(c, [(0, -t / 2), (l, -t / 2), (l, t / 2), (0, t / 2)], "#E3BE83"); poly(c, [(0, t * .12), (l, t * .12), (l, t / 2), (0, t / 2)], "#B98A52"); c.save(); c.translate(l, 0); c.scale(24 * k, 13 * k); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*rgb("#B3261E")); c.fill(); c.save(); c.translate(l - 5 * k, -4 * k); c.scale(10 * k, 3.6 * k); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*rgb("#E8705C")); c.fill()
    a = S.layer(d); S.shade(a, 4, 4, 8, .7); S.over(a)
def light(im, *a): return im * lamp(*a)
@functools.lru_cache(20)
def lamp(x, y, r=1500, warm="#FFD9A0", cool="#3A4C78", lo=.36):
    yy, xx = np.mgrid[0:H * Q, 0:W * Q].astype(np.float32) / Q; k = np.exp(-(np.hypot((xx - x) * 1.15, yy - y) / r) ** 2)[..., None]; return (k * 1.16 * np.array(rgb(warm), np.float32) ** .55 + (1 - k) * lo * np.array(rgb(cool), np.float32) ** .3).astype(np.float32)
def bulb(im, x, y, r=54):
    S = Scene(im); yy, xx = np.mgrid[0:H * Q, 0:W * Q].astype(np.float32) / Q; d = np.hypot(xx - x, yy - y)
    def b(c):
        c.set_line_width(7); c.move_to(x + 4, -10); c.curve_to(x - 8, y * .3, x + 6, y * .6, x, y - r * 1.9); c.set_source_rgb(*rgb("#1D1A1E")); c.stroke(); poly(c, [(x - 23, y - r * 2), (x + 23, y - r * 2), (x + 26, y - r * 1.05), (x - 26, y - r * 1.05)], "#2A2226"); poly(c, [(x - 23, y - r * 1.4), (x + 23, y - r * 1.4), (x + 24, y - r * 1.2), (x - 24, y - r * 1.2)], "#B98B45")
        p = np.vstack([ell(x, y, r, n=90)[np.r_[78:90, 0:58]], [(x - r * .5, y - r * .95), (x - 22, y - r * 1.25), (x + 22, y - r * 1.25), (x + r * .5, y - r * .95)]]); poly(c, p, "#FFF3CF")
    S.over(S.layer(b)); g = (.9 * np.exp(-(d / 70) ** 1.4) + .42 * np.exp(-(d / 260) ** 1.1))[..., None]; return 1 - (1 - np.clip(S.im, 0, 1)) * (1 - g * np.array(rgb("#FFD488"), np.float32))
@functools.lru_cache(8)
def film_grain(seed): return .012 * np.random.default_rng(seed).standard_normal((H, W, 1)).astype(np.float32)
def develop(im, seed=9):
    im = np.clip(im, 0, 1); hi = np.clip(im - .8, 0, 1); im = im + .5 * np.dstack([blur(hi[..., i], 18 * Q) for i in range(3)]); return im.reshape(H, Q, W, Q, 3).mean((1, 3)) + film_grain(seed)


# ---------- a film ----------
class PrintFilm(Film):
    """shots is [(start, fn(t)), ...]; fn returns the lit picture for film time t. push is [(time, zoom there, zoom at the next one), ...], kick is [(time, how hard), ...]."""
    def __init__(self, name, length, shots, score=None, push=((0, 1., 1.),), kick=(), shiver=None, focus=None, **k):
        super().__init__(name, length, shots, score, **k)
        self.push, self.kick, self.shiver, self.focus = list(push), list(kick), shiver or (lambda t: 0), focus or (lambda t: .5)

    def draw(self, f, ss=None):
        t = f / self.fps
        fn = [g for a, g in self.shots if t >= a - 1e-6][-1]
        im = Image.fromarray((np.clip(develop(fn(t), 9 + f % 6), 0, 1) * 255).astype(np.uint8))
        j = [j for j, p in enumerate(self.push) if t >= p[0] - 1e-6][-1]
        a, z0, z1 = self.push[j]
        b = self.push[j + 1][0] if j + 1 < len(self.push) else self.length
        z = z0 + (z1 - z0) * (t - a) / max(.01, b - a)
        s = sum(p * math.exp(-(t - a) / .13) for a, p in self.kick if 0 <= t - a < .7) + self.shiver(t)
        r = np.random.default_rng(f)
        dx, dy = s * r.uniform(-1, 1), s * r.uniform(-1, 1)
        z = max(z, 1 + 2.2 * (abs(dx) + abs(dy)) / W)
        fx, fy = W / 2, H * self.focus(t)
        return np.asarray(im if z == 1 and s == 0 else im.transform((W, H), Image.AFFINE, (1 / z, 0, fx - fx / z + dx, 0, 1 / z, fy - fy / z + dy), Image.BICUBIC))
