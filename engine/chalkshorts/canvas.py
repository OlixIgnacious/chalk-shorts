"""The drawing surface: ink outlines on greys from 0 (black) to 1 (white), y going down, and the parts every character is made of."""
import math
from contextlib import contextmanager
from pathlib import Path
import cairo
import numpy as np
from PIL import ImageFont
from .shapes import K, WH, curve, smooth

FONT = str(Path(__file__).with_name("fonts") / "instrument-serif-italic.ttf")


class Canvas:
    def __init__(self, w=1080, h=1920, ss=2, store=None):
        self.W, self.H, self.SS = w, h, ss
        self.s = cairo.ImageSurface(cairo.FORMAT_RGB24, w * ss, h * ss)
        self.begin()
        self.store = {} if store is None else store                  # what bg() has painted already

    def begin(self):
        self.c = c = cairo.Context(self.s)
        c.scale(self.SS, self.SS), c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.wk, self.words = 1., []
        self.t, self.groove = None, 0.                               # film time, and how hard everyone is feeling the beat; None is a still
        self.pulse, self.metre = None, 3                             # the beat we are on, if it is not the usual one
        self.jaw, self.bite, self.skin = 1., None, .90               # how far a "gape" is open, what is going into it, and the muzzle's grey
        self.base = c.get_matrix()

    def alive(self, seed, eye, sx, sy, head):
        """Nobody in a rubber-hose cartoon ever stands still: down on the beat, up between, and a blink now and then."""
        if self.t is None:
            return eye, sx, sy, head
        b, g = (self.t - 1) * 3 if self.pulse is None else self.pulse, self.groove
        q = math.cos(2 * math.pi * b) * (1 if int(b) % self.metre == 0 else .6) * g
        sy, sx = sy * (1 - .050 * q) * (1 + .008 * math.sin(3 * self.t + seed)), sx * (1 + .034 * q)
        head = (head[0] + 6 * g * math.sin(math.pi * b + seed), head[1] - 5 * g * math.cos(2 * math.pi * b - .9), head[2] + 4 * g * math.sin(math.pi * b + seed))
        if eye in ("pie", "wide", "flat") and (self.t + seed * .77) % 2.7 < .09:
            eye = "shut"
        return eye, sx, sy, head

    @contextmanager
    def at(self, x, y, s=1., rot=0, flip=False, sx=1., sy=1.):
        """A smaller character keeps a line nearly as heavy as a big one."""
        self.c.save()
        self.c.translate(x, y), self.c.rotate(math.radians(rot)), self.c.scale((-s if flip else s) * sx, s * sy)
        old, self.wk = self.wk, self.wk * s ** -.45
        yield
        self.wk = old
        self.c.restore()

    def shape(self, p, g, lw=6.5, ink=K):
        self._shape(p, g, lw * self.wk, ink)

    def line(self, p, w, g=K, bend=True):
        self._line(p, w * self.wk, g, bend)

    def raw(self, p, w, g):
        self._line(p, w, g, False)

    def hose(self, a, b, bend, w, g):
        """A limb with no bones in it. Returns the way it is going when it gets there."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6)
        l = curve([a, a + d * .33 + n * bend, a + d * .72 + n * bend * .82, b])
        self.raw(l, w + 9 * self.wk, K), self.raw(l, w, g)
        e = l[-1] - l[-10]
        return math.degrees(math.atan2(e[1], e[0]))

    def mitt(self, x, y, k, ang, kind="grip", up=1):
        """The wrist comes in from behind; the thumb is on the up side."""
        with self.at(x, y, k, ang, sy=up):
            if kind == "open":
                self.oval(16, -23, 18, 9, WH, 5.5, -62)
                for a, b, r in ((43, -17, -27), (52, 1, 2), (42, 18, 30)):
                    self.oval(a, b, 20, 9.5, WH, 5.5, r)
                self.oval(16, 0, 21, 21, WH, 5.5)
                self.blob([(8, -15), (28, -18), (42, -12), (43, 12), (28, 18), (8, 15)], WH, 0)
                self.line([(38, -8), (27, -6)], 3.4, bend=False), self.line([(38, 10), (27, 8)], 3.4, bend=False)
            elif kind == "point":
                self.oval(52, -8, 25, 9, WH, 5.5, -4)
                self.oval(18, 1, 23, 22, WH, 5.5), self.oval(35, 7, 10, 9, WH, 5), self.oval(30, 17, 10, 8, WH, 5)
                self.blob([(20, -14), (36, -14), (38, -4), (22, 0)], WH, 0)
                self.oval(16, -14, 15, 8, WH, 5.5, -20)
            else:
                for b in (-13, 1, 14):
                    self.oval(35, b, 12, 9, WH, 5.5)
                self.oval(18, 0, 22, 21, WH, 5.5)
                self.blob([(20, -14), (34, -13), (37, 0), (34, 14), (20, 14)], WH, 0)
                self.line([(40, -6), (29, -5)], 3.2, bend=False), self.line([(40, 8), (29, 7)], 3.2, bend=False)
                self.oval(20, -15, 16, 8.5, WH, 5.5, 12)
            self.oval(-5, 0, 9, 17, WH, 5.5)

    # ---- faces ----
    def eyes(self, spots, rx, ry, mode, look):
        for i, (x, y) in enumerate(spots):
            q = 1 if i == 0 else -1
            if mode == "sleep" or (mode == "peek" and i == 0):       # lids down, lashes and all
                self.line([(x - rx * .85, y), (x, y + ry * .34), (x + rx * .85, y)], 7.5)
            elif mode == "squeeze":
                self.squeeze(x, y, rx * .72, q)
            elif mode == "shut":
                self.line([(x - rx * .8, y + 5), (x, y - ry * .32), (x + rx * .8, y + 5)], 7.5)
            elif mode == "faint":
                self.line([(x - rx * .6, y - ry * .42), (x + rx * .6, y + ry * .42)], 7.5, bend=False), self.line([(x + rx * .6, y - ry * .42), (x - rx * .6, y + ry * .42)], 7.5, bend=False)
            elif mode == "wide":
                self.oval(x, y - ry * .1, rx * 1.18, ry * 1.2, WH, 5.5), self.oval(x + rx * look[0], y + ry * look[1], rx * .32, ry * .28, K, 0)
            elif mode == "flat":                                     # unimpressed
                self.pie(x, y, rx, ry, -40, look)
                a = np.linspace(math.pi, 2 * math.pi, 20)
                self.shape(np.r_[np.c_[x + np.cos(a) * rx * 1.04, y + np.sin(a) * ry * 1.04]], self.lid, 5.5)
            else:
                self.pie(x, y, rx, ry, -40 if look[0] >= 0 else -140, look)

    def gape(self, x, y, w):
        """As wide as it goes: the jaw drops out of the muzzle by self.jaw (0 to 1). self.bite(c), drawn about the middle of the mouth, goes in
        behind the lower lip and never over the chin."""
        j = max(.12, self.jaw)
        a, b, d = w * .74, w * (.10 + .62 * j), w * (.04 + .24 * j)
        jaw = [(-a * 1.05, -b * .30), (-a * .94, b * .55 + d), (-a * .36, b * 1.12 + d), (a * .40, b * 1.10 + d), (a * .96, b * .50 + d), (a * 1.05, -b * .34), (0, -b * .5)]
        hole = [(-a * .90, -b * .34), (-a * .50, -b * .62), (a * .10, -b * .70), (a * .72, -b * .58), (a * .92, -b * .34), (a * .82, b * .46), (a * .34, b * .98), (-a * .32, b), (-a * .80, b * .50)]
        with self.at(x, y):
            self.blob(jaw, self.skin, 6)
            inside = smooth(hole)
            self.shape(inside, K, 5)
            self.c.save(), self.path(inside), self.c.clip()
            self.oval(a * .02, b * .98, a * .56, b * .46, .62, 0), self.line([(a * .02, b * .62), (a * .03, b * .92)], 4, .45, False)      # the tongue
            self.shape([(-a, -b), (a, -b), (a, -b * .36), (-a, -b * .30)], WH, 4)                                                       # upper teeth
            self.c.restore()
            if self.bite:                                            # everything above the mouth, and the mouth itself down to the lip
                lip = inside[inside[:, 1] > 0]
                lip = lip[np.argsort(lip[:, 0])]
                self.c.save(), self.path(np.r_[[(-9 * w, -9 * w)], [(-9 * w, 0)], [(-a * .88, 0)], lip, [(a * .90, 0)], [(9 * w, 0)], [(9 * w, -9 * w)]]), self.c.clip()
                self.bite(self)
                self.c.restore()
                self.line(lip[::4], 6)

    def mouth(self, x, y, w, mode):
        if mode == "gape":
            self.gape(x, y, w)
        elif mode == "teeth":
            self.teeth(x, y, w * .62, w * .25, -6, 5)
        elif mode == "open":
            self.blob([(x - w * .42, y - w * .22), (x + w * .2, y - w * .32), (x + w * .5, y - w * .12), (x + w * .2, y + w * .42), (x - w * .22, y + w * .36)], K, 4), self.oval(x + w * .06, y + w * .24, w * .24, w * .11, .68, 0, -12)
        elif mode == "o":
            self.oval(x, y + 2, w * .19, w * .23, K, 4)
        elif mode == "flat":
            self.line([(x - w * .36, y + 3), (x + w * .36, y - 3)], 6, bend=False)
        elif mode == "worry":
            self.line([(x + w * (-.45 + .18 * i), y + (4 if i % 2 else -5)) for i in range(6)], 5.5)
        elif mode == "frown":
            self.line([(x - w * .4, y + 10), (x, y - 6), (x + w * .4, y + 6)], 6)
        elif mode == "smile":
            self.line([(x - w * .5, y - w * .16), (x - w * .1, y + w * .14), (x + w * .5, y - w * .22)], 6), self.line([(x - w * .58, y - w * .1), (x - w * .46, y - w * .24)], 5, bend=False)

    # ---- words ----
    def text(self, s, x, y, size, g=WH):
        x, y = self.c.user_to_device(x, y)                           # it is set later, over the finished frame
        self.words.append((s, x / self.SS, y / self.SS, size, g))

    def plate(self, *lines, y=300, size=92):
        """A title card, let into the picture."""
        f = ImageFont.truetype(FONT, size)
        self.c.save(), self.c.set_matrix(self.base)                   # a card does not shake with the picture
        w, h = max(f.getlength(l) for l in lines) / 2 + 58, len(lines) * size * .52 + 34
        b = lambda d: [(540 - w + d, y - h + d), (540 + w - d, y - h + d), (540 + w - d, y + h - d), (540 - w + d, y + h - d)]
        self.shape(b(0), .06, 5, .02), self.shape(b(13), .06, 3.5, .90)
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.oval(540 + sx * (w - 13), y + sy * (h - 13), 9, 9, .90, 0)
        for i, l in enumerate(lines):
            self.text(l, 540, y + (i - (len(lines) - 1) / 2) * size * 1.02 + size * .27, size)
        self.c.restore()

    # ---- lines and shapes, before the pen's weight ----
    def path(self, p, close=True):
        self.c.move_to(*p[0])
        for q in p[1:]:
            self.c.line_to(*q)
        if close:
            self.c.close_path()

    def _shape(self, p, g, lw=6.5, ink=K):
        self.path(p)
        self.c.set_source_rgb(g, g, g)
        self.c.fill_preserve() if lw else self.c.fill()
        if lw:
            self.c.set_source_rgb(ink, ink, ink)
            self.c.set_line_width(lw)
            self.c.stroke()

    def blob(self, pts, g, lw=6.5, ink=K):
        self.shape(smooth(pts), g, lw, ink)

    def oval(self, x, y, rx, ry, g, lw=6.5, rot=0, ink=K):
        a, r = np.linspace(0, 2 * np.pi, 90, endpoint=False), math.radians(rot)
        u, v = np.cos(a) * rx, np.sin(a) * ry
        self.shape(np.c_[x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r)], g, lw, ink)

    def _line(self, p, w, g=K, bend=True):
        self.path(curve(p) if bend and len(p) > 2 else p, False)
        self.c.set_source_rgb(g, g, g)
        self.c.set_line_width(w)
        self.c.stroke()

    def swell(self, p, w, g=K):
        """A brush line, thick in the middle."""
        l = curve(p)
        t = np.linspace(0, np.pi, len(l))
        for i in range(len(l) - 1):
            self.c.set_source_rgb(g, g, g)
            self.c.set_line_width(max(1.6, w * math.sin(t[i]) ** .7))
            self.path(l[i:i + 2], False)
            self.c.stroke()

    def limb(self, p, w, g):
        self.line(p, w + 9)
        self.line(p, w, g)

    # ---- parts everybody shares ----
    def glove(self, x, y, k=1., tilt=0):
        """Flat against something at x; the wrist comes in from the left."""
        c = self.c
        c.save()
        c.translate(x, y), c.rotate(math.radians(tilt)), c.scale(k, k)
        for a, b, r in ((-37, -30, -30), (-20, -38, -5), (-3, -31, 20)):   # three fingers, spread up the wall
            self.oval(a, b, 9.5, 21, WH, 5.5, r)
        self.oval(-6, 20, 8.5, 17, WH, 5.5, -52)                     # the thumb, braced under them
        self.oval(-23, 2, 20, 22, WH, 5.5)
        self.blob([(-37, -14), (-34, -27), (-20, -30), (-6, -26), (-6, -12), (-12, 8), (-32, 8)], WH, 0)      # no seam where the fingers grow
        for u, v in (((-29, -25), (-27, -12)), ((-12, -25), (-14, -12))):
            self.line([u, v], 3.6)
        self.oval(-43, 9, 9, 16, WH, 5.5, 12)
        c.restore()

    def shoe(self, x, y, k=1., tilt=0, g=.30):
        """Toe to the right, sole on y."""
        c = self.c
        c.save()
        c.translate(x, y), c.rotate(math.radians(tilt)), c.scale(k, k)
        self.blob([(-34, -4), (-36, -30), (-14, -40), (8, -34), (34, -42), (62, -26), (62, -4)], g)
        self.blob([(-37, -8), (12, -9), (66, -8), (64, 4), (10, 4), (-36, 4)], .12, 4)
        self.swell([(24, -33), (38, -36), (50, -26)], 6, .85)
        self.oval(-20, -38, 17, 7, WH, 5)
        c.restore()

    def pie(self, x, y, rx, ry, cut=-35, look=(.22, .05)):
        self.oval(x, y, rx, ry, WH, 5.5)
        px, py, a, b = x + rx * look[0], y + ry * look[1] + ry * .14, rx * .62, ry * .70
        self.oval(px, py, a, b, K, 0)
        t = np.radians(np.linspace(cut - 27, cut + 27, 12))
        self.shape(np.r_[[(px, py)], np.c_[px + np.cos(t) * a * 1.12, py + np.sin(t) * b * 1.12]], WH, 0)

    def squeeze(self, x, y, r, q):
        self.line([(x - q * r, y - r * .85), (x + q * r, y), (x - q * r, y + r * .85)], 7.5, bend=False)

    def teeth(self, x, y, w, h, rot=0, n=5):
        c = self.c
        c.save()
        c.translate(x, y), c.rotate(math.radians(rot))
        self.blob([(-w, -h * .7), (0, -h), (w, -h * .8), (w * 1.04, h * .7), (0, h), (-w, h * .8)], WH, 5.5)
        self.line([(-w + 3, 0), (w - 2, 0)], 3.2)
        for d in np.linspace(-w, w, n + 2)[1:-1]:
            self.line([(d, -h + 3), (d, h - 3)], 3.2)
        c.restore()

    def sweat(self, x, y, k, a):
        c = self.c
        c.save()
        c.translate(x, y), c.rotate(math.radians(a)), c.scale(k, k)
        self.blob([(0, -20), (8, -2), (7, 9), (0, 13), (-7, 9), (-8, -2)], WH, 4.5)
        c.restore()
