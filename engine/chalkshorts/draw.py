"""Shared drawing: backgrounds, light, impact, lettering that pops in, the camera."""
import math
import cairo
import numpy as np
from .canvas import Canvas
from .cast import notes
from .lettering import brush
from .motion import FPS, cos, pi, pop, ring, sin, u
from .shapes import K, WH

W, H = 1080, 1920


def bg(c, key, fn):
    """Painted once in each worker, then laid under every frame that uses it."""
    if key not in c.store:
        d = Canvas(c.W, c.H, c.SS, c.store)
        fn(d)
        d.s.flush()
        c.store[key] = d.s
    c.c.save(), c.c.scale(1 / c.SS, 1 / c.SS), c.c.set_source_surface(c.store[key]), c.c.paint(), c.c.restore()


def shake(c, a):
    r = np.random.default_rng(int(c.t * FPS) + 7)
    c.c.translate(*(r.uniform(-1, 1, 2) * a))


def camera(c, z, x, y):
    c.c.translate(540, 960), c.c.scale(z, z), c.c.translate(-x, -y)


def word(c, s, x, y, h, w, rot, at, seed, until=99.):
    p = pop(c.t, at, .22, 3.2) * (1 - u(c.t, until, .12))
    if p > .02:
        with c.at(x, y, p):
            brush(c, s, 0, 0, h, w, WH, rot + 3 * ring(c.t, at, 4, 4), 9, seed)


def plink(c, x, y, at, until=99., say="plink"):
    if at - .001 <= c.t < until:
        y -= 20 * ring(c.t, at, 3, 6)
        c.oval(x, y, 116 if say == "plink" else 96, 47, .06, 5, ink=.9), c.text(say, x, y + 22, 78, WH)


def drift(c, spots):
    """Notes, going up."""
    for i, (x, y, k, r, two) in enumerate(spots):
        a = (c.t * .45 + i * .37) % 1
        k *= min(1, a * 6, (1 - a) * 6)
        if k > .05:
            notes(c, ((x + 26 * sin(6 * a + i), y + 90 - 210 * a, k, r + 14 * sin(5 * a + 2 * i), two),))


def wash(c, a, b, y1=H):
    k = cairo.LinearGradient(0, 0, 0, y1)
    k.add_color_stop_rgb(0, a, a, a), k.add_color_stop_rgb(1, b, b, b)
    c.c.set_source(k), c.c.paint()


def glow(c, x, y, r, a=.4, g=1.):
    k = cairo.RadialGradient(x, y, r * .1, x, y, r)
    k.add_color_stop_rgba(0, g, g, g, a), k.add_color_stop_rgba(1, g, g, g, 0)
    c.c.set_source(k), c.c.rectangle(x - r, y - r, 2 * r, 2 * r), c.c.fill()


def stars(c, seed, y1, n=11):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, s = 60 + r.random() * 960, 90 + r.random() * (y1 - 90), 9 + 9 * r.random()
        a = np.arange(8) * math.pi / 4 + r.random()
        q = np.where(np.arange(8) % 2, s * .34, s * 1.25)
        c.shape(np.c_[x + np.cos(a) * q, y + np.sin(a) * q], .93, 0)


def moon(c, x, y, s=1., mood="side", look=(.34, .18), flip=False):
    glow(c, x, y, 330 * s)
    with c.at(x, y, s, 0, flip):
        c.oval(0, 0, 112, 112, .93, 6, ink=.16), c.oval(-46, -48, 13, 9, .8, 0), c.oval(50, 74, 17, 12, .8, 0), c.oval(-64, 50, 9, 7, .8, 0)
        for u in (-4, 54):
            c.lid = .93
            c.eyes([(u, -20)], 19, 27, "wide" if mood == "scared" else "pie", look)
        c.swell([(-30, -56), (-6, -64), (12, -54)], 8), c.swell([(38, -56), (58, -68), (76, -60)], 8)
        c.blob([(26, 0), (50, 10), (48, 28), (26, 26)], .93, 5)
        c.oval(28, 60, 15, 19, K, 0) if mood == "scared" else c.swell([(-12, 50), (24, 70), (60, 42)] if mood == "happy" else [(-6, 56), (26, 48), (60, 58)], 8)


def shade(c, x, y, w, k=.62):
    c.oval(x, y, w, w * .11, k, 0)


def lines(c, x, y, r0, r1, n=18, w=8, g=WH, a0=0., a1=2 * math.pi):
    for i, a in enumerate(np.linspace(a0, a1, n, endpoint=False)):
        q = r1 * (1 if i % 2 else .84)
        c.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + q * math.cos(a), y + q * math.sin(a))], w * (1 if i % 2 else .6), g, False)


def iris(c, x, y, r):
    c.c.save()
    c.c.rectangle(-10, -400, W + 20, H + 800), c.c.arc_negative(x, y, r, 2 * math.pi, 0)
    c.c.set_source_rgb(.03, .03, .03), c.c.fill(), c.c.restore()
