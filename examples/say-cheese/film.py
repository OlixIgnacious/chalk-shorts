"""Say Cheese!: Fox wants one nice photograph of everybody. 34 s. The music is Chopin's Minute Waltz; every time comes from score.CUE."""
import math
import numpy as np
import sets
from sets import PLACE, camera, garden, group, heap, p1, p2, p3, p4, photo, spine, sun, table, wall
from score import CUE as C, LENGTH, MAD, Q, score
from chalkshorts import H, K, W, WH, Film, arc, bg, brush, ease, lines, look, pop, ring, shade, shake, snail, toon, u, whale, word

sin, cos, pi = math.sin, math.cos, math.pi
mix = lambda a, b, q: a + (b - a) * q


def outdoors(c, mood="smile", at=(600, 1450)):
    bg(c, "garden", lambda d: garden(d, None))
    t = c.t
    sun(c, 868, 330 + 6 * sin(2.2 * t), .92 * (1 + .02 * sin(4 * t)), mood, look(868, 330, *at))


def beat(c, a, q=Q, g=.7):
    c.pulse, c.metre, c.groove = (c.t - a) / q, 3, g


def wheels(t, r=64):
    """Legs going round and Fox going nowhere."""
    a = 34 * t
    return ((r * cos(a), -26 - r * .6 * max(-.4, sin(a)), -40 * cos(a)), (-r * cos(a), -26 + r * .6 * min(.4, sin(a)), 40 * cos(a)))


def dust(c, x, y, t, k=1., way=-1):
    for i in range(5):
        a = (2.6 * t + i / 5) % 1
        r = (14 + 34 * a) * min(1, 4 * (1 - a)) * k
        c.oval(x + way * (30 + 130 * a), y - 40 * a * (i % 2 + .4), r, r * .7, WH, 5, ink=.5)


def stone(c):
    c.blob([(506, 1812), (520, 1778), (560, 1768), (592, 1786), (600, 1814)], .50, 6)


def tick(c, k, at, x, y):
    t = c.t
    if at <= t < at + .75:
        y -= 26 * ease(t, at, .7)
        c.text("tick", x, y, int(86 - 14 * u(t, at, .7)), .08), c.line([(x - 64, y + 18), (x + 58, y + 14)], 4, .3, False)


def at_camera(c, t, press, x=356, y=1830):
    """Fox, seeing to it."""
    p = arc(t, press - .1, .25)
    camera(c, rot=2 * ring(t, press, 4, 6) if t >= press else 0, press=t >= press - .05)
    toon(c, "fox", x, y, .96, flip=True, eye="shut" if t < press + .15 else "pie", look=(.4, .1), mouth="smile", near=(-54, -130, 24), far=(62 + 26 * p, -400, 40, "point", 160))


# ---------- one ----------
def f_one(c):
    t = c.t
    pr, da, tr, ck = C["press1"], C["dash1"], C["trip"], C["click1"]
    beat(c, 0, g=.75 if t < tr else 0.)
    fx = 356 if t < da else mix(356, 470, u(t, da, tr - da) ** 1.6)
    seen = {n: (look(PLACE[n][0], PLACE[n][1] - 260 * PLACE[n][2], fx + 60, 1650, PLACE[n][3])) for n in ("hare", "bear", "hog", "mouse")}
    on = t >= pr + .35
    outdoors(c, "o" if t >= tr else "smile", (fx, 1650))
    m = dict(mouth="o", eye="wide") if t >= tr + .1 else {}
    group(c, ("hare", "bear", "hog", "mouse"), **{n: dict({"look": seen[n]} if on else {}, **m) for n in seen})
    sets.gap(c) if t < tr else None
    stone(c) if t >= .0 else None
    if t < pr + .35:
        at_camera(c, t, pr)
    else:
        camera(c)
        if t < da:                                                   # a run-up, on the spot
            w = u(t, pr + .35, .25)
            dust(c, 340, 1826, t, w)
            toon(c, "fox", 356 - 16 * w, 1822, .95, rot=8 * w, eye="wide", look=(.42, 0), mouth="teeth", near=(130, -280 + 30 * sin(30 * t), 20, "open"), far=(170, -250 - 30 * sin(30 * t), 20, "open"), feet=wheels(t))
        elif t < tr:
            q = u(t, da, tr - da)
            dust(c, fx - 20, 1826, t, .8)
            toon(c, "fox", fx, 1816 - 16 * abs(sin(30 * t)), .95, rot=18, eye="wide", look=(.42, 0), mouth="teeth", near=(150, -300, 20, "open"), far=(186, -250, 20, "open"), feet=wheels(t, 90), sx=1.08)
        else:                                                        # the stone
            q = u(t, tr, .45)
            z = 170 * sin(pi * q)
            b = .22 * ring(t, tr + .45, 3, 6) if q >= 1 else 0
            shade(c, mix(500, 640, q), 1800, 210, .60)
            toon(c, "fox", mix(500, 430, q), mix(1810, 1790, q) - z, .90, rot=mix(18, 89, q), head=(10 * q, 0, -20 * q), eye="wide" if q < 1 else "faint", look=(.42, .1), mouth="o", near=(60, -480 + 30 * sin(26 * t) * (q < 1), 30, "open"), far=(140, -470, 20, "open"), feet=((60, -20, 40), (-50, -10, 60)), sx=1 - .5 * b, sy=1 + b)
            if t < tr + .3:
                lines(c, 540, 1770, 50, 120, 9, 9, WH, -2.8, -.3)
    k = pop(t, -1., .3) * (1 - ease(t, 1.25, .3))
    if k > .03:
        s = 1 + .03 * cos(2 * pi * t / Q)
        for w_, x, y, h, g, r, bo, sd in (("SAY", 330, 600, 150, 36, -5, 10, 2), ("CHEESE!", 540, 800, 158, 38, -2, 13, 6)):
            with c.at(x, y - 260 * (1 - k), k * s):
                brush(c, w_, 0, 0, h, g, WH, r, bo, sd)
    for i, (x, y) in enumerate(((300, 700), (540, 600), (780, 700), (420, 640), (660, 600), (860, 720))):
        tick(c, i, 1.5 + .5 * i, x, y)


# ---------- the shutter ----------
def f_click(c, a):
    t = c.t - a
    if t < .07:
        c.c.set_source_rgb(1, 1, 1), c.c.paint()
        return
    c.c.set_source_rgb(.98, .98, .98), c.c.paint()
    z = 1 + .35 * u(t, .07, .3)
    j = .05 * (int(c.t * 12) % 2)
    lines(c, 540, 900, 380 * z, 900 * z, 30, 46, .80, j, j + 2 * pi)
    n = np.arange(36) * pi / 18 + j
    r = np.where(np.arange(36) % 2, 330, 430) * pop(t, .07, .15, 2.4)
    c.shape(np.c_[540 + np.cos(n) * r, 900 + np.sin(n) * r * .72], WH, 8)
    brush(c, "CLICK!", 540, 900, 170, 40, .62, -5 + 60 * j, 12, 3)


def f_print(c, scene, land, rot, k, cx, cy, until):
    t = c.t
    bg(c, "table", table)
    q = u(t, land - .27, .27)
    b = ring(t, land, 4, 7) if t >= land else 0
    slow = 1 + .045 * u(t, land, until - land)                       # leaning in, for a better look
    y = mix(-700, 900, q * q) - 16 * abs(b)
    c.c.save(), c.c.translate(540, 900), c.c.scale(slow, slow), c.c.translate(-540, -900)
    if 0 <= t - land < .25:
        lines(c, 540, 900, 560 + 500 * (t - land), 700 + 700 * (t - land), 20, 12, .55)
    photo(c, 540, y, 900, rot + 26 * (1 - q) + 2.2 * b, scene, k, cx, cy)
    c.c.restore()


# ---------- two ----------
def dash_in(c, t, a, z, press):
    """From the camera to his place, over the stone this time."""
    q = u(t, a, z - a)
    x, y = mix(356, 452, q ** .8), mix(1826, 1560, q)
    hop = 150 * sin(pi * min(1, q * 1.15)) * (q < .87)
    if t < z:
        dust(c, x - 10, y, t, .8)
        toon(c, "fox", x, y - hop, mix(.95, .82, q), rot=16 - 10 * q, eye="wide", look=(.42, 0), mouth="teeth", near=(150, -300, 20, "open"), far=(186, -250, 20, "open"), feet=wheels(t, 90), sx=1.05)
        return None
    s = .16 * ring(t, z, 3, 6)
    dust(c, 420, 1560, t, 1 - u(t, z, .5)) if t < z + .5 else None
    return dict(sy=1 - s, sx=1 + .7 * s)


def f_two(c):
    t = c.t
    pr, da, sp, a1, a2, ch, ck = (C[k] for k in ("press2", "dash2", "spot", "ah1", "ah2", "choo", "click2"))
    beat(c, ck - 16 * Q, g=.75 if t < a1 else 0.)
    burst = t >= ch
    worry = t >= a2 - .05
    outdoors(c, "o" if worry else "smile", (690, 1450))
    big = .5 * ease(t, a1, .4) + .5 * ease(t, a2, .6)
    wig = 3 * sin(50 * t) * (a1 - .35 < t < ch)
    toward = lambda n: look(PLACE[n][0], PLACE[n][1] - 250 * PLACE[n][2], 690, 1440, PLACE[n][3])
    o = {}
    for n in ("hare", "bear", "mouse", "fox"):
        o[n] = dict(eye="wide", look=toward(n), mouth="worry" if n != "mouse" else "o") if worry else dict(eye="shut" if t > sp + .2 and n != "mouse" else "pie", mouth="smile")
        if burst:
            o[n] = dict(eye="squeeze", mouth="o", rot=-6 if PLACE[n][0] < 690 else 6)
    if t < a1 - .35:
        o["hog"] = dict(eye="pie", mouth="smile")
    elif not burst:
        up = t >= a1
        o["hog"] = dict(eye="squeeze" if up else "pie", look=(.3, .3), mouth="open" if up else "worry", head=(-8 * big + wig, -18 * big, -26 * big), near=(-60, -120, 20), far=(130, -190 - 20 * big, -20, "open"), sy=1 + .10 * big, sx=1 + .06 * big)
    else:
        o["hog"] = dict(eye="squeeze", mouth="open", bald=True, head=(16, 14, 24), rot=8, sy=.86, sx=1.12, near=(-90, -60, 20, "open"), far=(130, -60, -20, "open"))
    who = ["hare", "bear", "hog", "mouse"]
    stone(c)
    if t >= sp:
        k = dash_in(c, t, da, sp, pr) or {}
        pant = .03 * sin(22 * t) * (t < a1)
        o["fox"].update(**({} if burst or worry else dict(mouth="teeth")), sy=k.get("sy", 1) + pant, sx=k.get("sx", 1), **({} if burst else dict(near=(-60, -130, 24), far=(66, -120, -24))))
        who.insert(2, "fox")
    group(c, who, **o)
    if t < pr + .3:
        at_camera(c, t, pr)
    else:
        camera(c)
        if t < da:
            dust(c, 340, 1826, t), toon(c, "fox", 340, 1822, .95, rot=8, eye="wide", look=(.42, 0), mouth="teeth", near=(130, -280, 20, "open"), far=(170, -250, 20, "open"), feet=wheels(t))
        elif t < sp:
            dash_in(c, t, da, sp, pr)
    if t >= sp and t < a1:
        a = (2 * t) % 1
        c.sweat(372 - 40 * a, 1230 + 60 * a * a, 1. * min(1, 4 * (1 - a)), -40)
    if a1 <= t < ch:
        c.text("ah…", 640, 1690, 84, .06)
    if a2 <= t < ch:
        c.text("ah…", 780, 1760, 124, .06)
    if burst:                                                        # everything he had
        d = (t - ch) / .15
        for i in range(34):
            a = i * 2 * pi / 34
            r = 130 + 560 * d * (.7 + .3 * sin(i * 5.1))
            spine(c, 690 + r * cos(a), 1450 + r * sin(a) * .9, a, 1.6)
        lines(c, 690, 1450, 120 + 200 * d, 300 + 420 * d, 18, 14, WH)
        word(c, "CHOO!", 560, 820, 190, 44, -6, ch, 3)
    for i, (x, y) in enumerate(((300, 700), (540, 600), (780, 700), (420, 640), (660, 600), (860, 720), (300, 700))):
        if pr + .25 + .5 * i < a2:
            tick(c, i, pr + .25 + .5 * i, x, y)


# ---------- three ----------
def f_three(c):
    t = c.t
    pr, sp, mo, pu, ck = (C[k] for k in ("press3", "spot3", "more", "push", "click3"))
    beat(c, ck - 12 * Q, g=.6 if t < mo else 0.)
    here = ease(t, mo - .1, .55)
    p = u(t, pu, ck - pu)
    step = (min(4.999, p * 5) // 1 + ease(p * 5 % 1, 0, .6)) / 5 if p < 1 else 1.
    outdoors(c, "o" if t >= mo else "smile", (900, 1300))
    sq = .30 * step
    shove = lambda n, k: PLACE[n][0] - k * step
    e = lambda n: dict(eye="wide", mouth="o", look=look(PLACE[n][0], PLACE[n][1] - 250 * PLACE[n][2], 1010, 1250, PLACE[n][3])) if here > .3 else dict(eye="pie", mouth="smile")
    bald = dict(bald=True)
    who = ["hare", "bear", "hog", "mouse"] + (["fox"] if t >= sp else [])
    who = [n for n in ("hare", "bear", "fox", "hog", "mouse") if n in who]
    group(c, who, hare=dict(e("hare"), x=shove("hare", 150), rot=-12 * step, sx=1 - sq), bear=dict(e("bear"), x=shove("bear", 330), rot=-14 * step, sx=1 - sq, mouth="worry" if here > .3 else "smile"), hog=dict(e("hog"), **bald, x=shove("hog", 230), rot=-10 * step, sx=1 - sq), mouse=dict(e("mouse"), x=shove("mouse", 330), y=1580 + 40 * step, rot=-14 * step),
          fox=dict(dict(eye="flat", look=(.42, 0), mouth="flat") if here > .5 else dict(eye="shut", mouth="teeth"), x=shove("fox", 110), rot=-8 * step, sx=1 - sq))
    stone(c)
    if here > 0:
        w = 12 * sin(16 * t) * (step < .05)
        lurch = .04 * sin(pi * (p * 5 % 1)) if 0 < p < 1 else 0
        s = mix(.92, 1.42, step)
        x, y = mix(mix(1500, 1010, here), 650, step), mix(1560, 1800, step)
        shade(c, x, y + 4, 270 * s, .60)
        whale(c, x, y, s, flip=True, eye="shut", mouth="smile" if t > mo + 1. or int(t * 9) % 2 else "open", near=(-190, -400 + 2 * w, -50, "open", -112 + w) if step < .6 else (-60, -110), far=(270, -110), sx=1 + lurch, sy=1 - lurch)
    if t < pr + .1:
        at_camera(c, t, pr)
    else:
        camera(c)
        if t < sp:
            dash_in(c, t, pr + .1, sp, pr)
    k = pop(t, mo, .22) * (1 - ease(t, pu + .2, .2))
    if k > .05:
        with c.at(720, 700, k):
            c.oval(0, 0, 300, 92, WH, 6), c.shape([(140, 72), (210, 170), (210, 56)], WH, 0), c.line([(142, 80), (210, 170), (208, 62)], 6, bend=False)
        if k > .96:
            c.text("Room for one more?", 720, 722, 76, .06)


# ---------- enough ----------
def curse(c, x, y, r, t):
    for i, a in enumerate((-46, 0, 46)):
        with c.at(x + a, y + 9 * sin(26 * t + i), 1., r):
            if i == 0:
                c.line([(18 * cos(s) * s / 7, 18 * sin(s) * s / 7) for s in np.linspace(0, 11, 26)], 6)
            elif i == 1:
                for p in (((-14, -16), (14, 16)), ((14, -16), (-14, 16)), ((0, -20), (0, 20))):
                    c.line(p, 7, bend=False)
            else:
                c.line([(0, -20), (0, 6)], 8, bend=False), c.oval(0, 19, 5, 5, K, 0)


def f_quarrel(c):
    t = c.t
    qu, to, hp, gi, la, sn, bu, ck = (C[k] for k in ("quarrel", "topple", "heap", "giggle", "laugh", "snail", "bump", "click4"))
    c.groove = 0.
    if t < hp:
        f = u(t, to, hp - to)
        outdoors(c, "o")
        stone(c)
        st = abs(sin(12 * t))
        v = lambda n, a=9: a * sin(23 * t + n) * (f == 0)
        # every one of them flies from where he stood to where he will sit
        go = lambda a, b, n: (mix(a[0], b[0], f) + v(n), mix(a[1], b[1], f) - (300 + 50 * (n % 3)) * sin(pi * f), mix(a[2], b[2], f))
        turn = lambda n: 360 * f * (1 if n % 2 else -1)
        air = dict(eye="wide", mouth="o") if f > 0 else None
        x, y, s = go((880, 1430, .80), (640, 1500, .92), 0)
        whale(c, x, y - (120 * sin(pi * f)) * 0, s, flip=f < .5, rot=-14 * sin(pi * f), eye="wide", look=(.3 * sin(9 * t), .1), mouth="o" if f else "worry", near=(-20, -90), far=(260, -100))
        for n, (who, a, b, e) in enumerate((("hare", (610, 1440, .80), (640, 1590, .70), dict(eye="flat", look=(-.42, .1), mouth="teeth", far=(150, -260 + 30 * sin(19 * t), -20, "point", 10))),
                                            ("bear", (800, 1490, .80), (850, 1590, .74), dict(flip=True, eye="flat", look=(.42, .1), mouth="open" if int(t * 8) % 2 else "teeth", far=(190, -330 + 40 * sin(17 * t), -20, "point", 0))),
                                            ("hog", (690, 1620, .86), (750, 1650, .74), dict(bald=True, eye="squeeze", mouth="open", near=(-130, -190 + 40 * sin(21 * t), 20, "open"), far=(150, -200 - 40 * sin(21 * t), -20, "open"))),
                                            ("mouse", (920, 1650, .60), (560, 1676, .56), dict(flip=True, eye="flat", look=(.42, -.2), mouth="open", far=(150, -300 + 30 * sin(25 * t), -20, "point", -30))),
                                            ("fox", (400, 1700, 1.), (440, 1600, .78), dict(eye="flat", look=(.42, 0), mouth="teeth", near=(-130, -360 + 30 * st, 30, "grip"), far=(150, -360 + 30 * st, -30, "grip"), feet=((80, 0), (-50, -60 * st, -20)), head=(0, -8, 0))))):
            x, y, s = go(a, b, n + 1)
            shade(c, x, mix(a[1], b[1], f) + 6, 100 * s * (1 - .5 * sin(pi * f)), .60)
            toon(c, who, x, y - (24 * abs(sin(11 * t + n)) if n != 4 and not f else 0), s, rot=turn(n), **{**e, **(air or {})})
        if not f:
            for q in (-1, 1):
                for i in range(3):
                    a = (2.2 * t + i / 3) % 1
                    r = (12 + 30 * a) * min(1, 4 * (1 - a))
                    c.oval(412 + q * (60 + 70 * a), 1270 - 150 * a, r, r * .8, WH, 5)
            for i, (x, y, r) in enumerate(((620, 900, -8), (790, 830, 6), (950, 920, 12), (450, 960, -14))):
                if (int(5 * t) + i) % 4 != 0:
                    curse(c, x, y, r, t + i)
        camera(c)
        return
    shake(c, 24 * math.exp(-7 * (t - hp)))
    outdoors(c, "o" if t < gi else "smile", (640, 1450))
    b = 6 * ring(t, hp, 2.6, 5)
    if t < gi:                                                       # they look at each other
        l = .42 if (t - hp) % .5 < .25 else -.42
        md = {n: dict(eye="wide", look=(l if i % 2 else -l, 0), mouth="flat") for i, n in enumerate(("whale", "bear", "hare", "fox", "hog", "mouse"))}
        heap(c, False, lambda k: -b, md)
        if t < hp + .5:
            d = u(t, hp, .5)
            for i in range(10):
                q = -1 if i % 2 else 1
                r = (70 - 4 * i) * (1 - d) + 6
                c.oval(640 + q * (240 + 34 * i) * (.7 + .5 * d), 1640 - 60 * d * (i % 3), r, r * .72, WH, 5, ink=.5)
    else:
        n = 6 if t >= la else 1 + int(5 * u(t, gi + .1, la - gi - .1) * .99) if t > gi + .1 else 1
        order = ("mouse", "hog", "fox", "hare", "bear", "whale")
        md = {w: dict(eye="wide", look=(0, .2), mouth="smile") for w in order[n:]}
        heap(c, True, lambda k: 1.1 * sin(2 * pi * t / .165 / 1.5 + k) * (order.index(("whale", "bear", "hare", "fox", "hog", "mouse")[k]) < n), md)
        for i, (x, y, h, r) in enumerate(((330, 900, 96, -12), (560, 800, 120, 4), (800, 890, 104, 12), (450, 640, 84, -6), (720, 620, 92, 9))):
            for j in range(3):
                word(c, "HA", x + 24 * j * (-1) ** i, y - 30 * j, h, 24, r, la + .2 * i + 1.0 * j, i, la + .2 * i + 1.0 * j + .72) if la + .2 * i + j < bu - .5 else None
    k = 15 * (1 - math.exp(-9 * (t - bu))) + 7 * ring(t, bu, 3, 4) if t >= bu else 0
    x = mix(-330, 26, u(t, sn, bu - sn))
    s = .05 * abs(sin(4.4 * t)) * (t < bu)
    if t >= sn:
        snail(c, x - 14 * abs(ring(t, bu, 3, 6)) * (t >= bu), 1850, .84, eye="wide" if t >= bu else "flat", look=(.36, -.3) if t >= bu else (.3, 0), mouth="o" if t >= bu else "flat", sx=1 + s, sy=1 - s)
    camera(c, 150 + 3 * k, 1800, .80, k, press=t >= bu)
    if bu <= t < bu + .3:
        lines(c, 226, 1650, 30, 90, 7, 8, WH, -1.4, 1.2)


# ---------- the wall ----------
def f_wall(c):
    t = c.t
    w, e, l = C["wall"], C["end"], C["last"]
    c.groove = 0.
    z = mix(1.42, 1., ease(t, w, 1.0))
    c.c.save(), c.c.translate(540, 930), c.c.scale(z, z), c.c.translate(-540, -930)
    bg(c, "wall", wall)
    c.c.restore()
    k = pop(t, e, .25) * (1 + .06 * ring(t, l, 3, 4) * (t >= l))
    if k > .02:
        with c.at(540, 1420, k):
            brush(c, "THE END", 0, 0, 104, 24, WH, 0, 9, 4)
    s = .06 * abs(sin(4.4 * t))                                      # off to be late for something else
    snail(c, 180 + 46 * (t - w), 1836, .62 * 1., eye="flat" if t < l else "pie", look=(.3, 0) if t < l else (.0, -.42), mouth="smile", sx=1 + s, sy=1 - s)


def still(scene, name, rot, k, cx, cy, until):
    return lambda c: f_print(c, scene, C[name], rot, k, cx, cy, until)


CUTS = [(0, f_one), (C["again"], f_two), (C["third"], f_three), (C["quarrel"], f_quarrel), (C["wall"], f_wall)]
for n, (p, rot, k, cx, cy, z) in enumerate(((p1, -4, 1.12, 640, 1300, C["again"]), (p2, 3, 1.12, 640, 1300, C["third"]), (p3, -3, 1., 600, 1240, C["quarrel"]), (p4, 3, 1., 560, 1300, C["wall"])), 1):
    a = C[f"click{n}"]
    CUTS += [(a, lambda c, a=a: f_click(c, a)), (a + .33, still(p, f"land{n}", rot, k, cx, cy, z))]

film = Film("say-cheese", LENGTH, CUTS, score, irises=[(LENGTH - .02, 540, 930, "out")])

if __name__ == "__main__":
    film.main()
