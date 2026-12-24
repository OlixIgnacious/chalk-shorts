"""Say Cheese!: the garden, the camera, everybody's place, and the photographs."""
import math
import numpy as np
from chalkshorts import H, K, W, WH, brush, curve, glow, lines, shade, snail, toon, wash, whale


def sun(c, x, y, s=1., mood="smile", look=(.2, .3)):
    glow(c, x, y, 360 * s, .55)
    with c.at(x, y, s):
        a = np.arange(28) * math.pi / 14
        r = np.where(np.arange(28) % 2, 122, 164)
        c.shape(np.c_[np.cos(a) * r, np.sin(a) * r], .88, 6, .30), c.oval(0, 0, 108, 108, .97, 6, ink=.30)
        c.lid = .97
        c.eyes([(-28, -18), (34, -18)], 18, 27, "wide" if mood == "o" else mood if mood in ("squeeze", "shut") else "pie", look)
        c.mouth(4, 46, 62, "o" if mood == "o" else "smile")
        for q in (-1, 1):
            c.oval(q * 62, 24, 15, 10, .78, 0)


def garden(c, mood="smile", look=(.0, .4)):
    wash(c, .62, .92, 1200)
    if mood:                                                         # the film draws its own, to keep it moving
        sun(c, 868, 330, .92, mood, look)
    for x, y, k in ((210, 420, 1.), (560, 250, .7)):
        with c.at(x, y, k):
            c.blob([(-130, 20), (-120, -30), (-60, -40), (-30, -84), (40, -76), (66, -36), (124, -30), (134, 20), (0, 30)], .99, 5, .45)
    x = np.arange(-20, W + 21, 10.)
    c.shape(np.r_[np.c_[x, 960 - 70 * np.sin(x / 250 + .6)], [(W + 20, H), (-20, H)]], .74, 0)
    with c.at(120, 1120, 1.):                                        # a tree to stand under
        c.blob([(-34, 0), (-24, -200), (-30, -330), (30, -330), (26, -200), (40, 0)], .40)
        c.blob([(-190, -330), (-210, -460), (-130, -590), (0, -640), (130, -590), (206, -460), (180, -330), (60, -290), (-60, -290)], .52)
        for a, b in ((-90, -480), (40, -540), (100, -400), (-40, -380)):
            c.swell([(a - 30, b), (a, b + 16), (a + 30, b)], 7, .36)
    for k in range(13):                                              # fence
        u = -10 + 92 * k
        c.shape([(u, 1240), (u, 1064), (u + 28, 1030), (u + 56, 1064), (u + 56, 1240)], .97, 5, .35)
    for v in (1100, 1184):
        c.shape([(-20, v), (W + 20, v), (W + 20, v + 24), (-20, v + 24)], .97, 5, .35)
    c.shape(np.r_[np.c_[x, 1226 + 8 * np.sin(x / 130)], [(W + 20, H), (-20, H)]], .82, 6, .35)
    r = np.random.default_rng(4)
    for _ in range(34):
        u, v = r.random() * W, 1290 + r.random() * 580
        for q in (-9, 0, 9):
            c.line([(u + q * .4, v), (u + q, v - 20 - 8 * (q == 0))], 4, .52, False)
    for u, v in ((60, 1420), (1010, 1380), (960, 1780), (420, 1840), (700, 1800)):
        for a in range(5):
            c.oval(u + 14 * math.cos(a * 1.257), v + 14 * math.sin(a * 1.257), 10, 10, WH, 4, ink=.4)
        c.oval(u, v, 7, 7, .45, 0)


def camera(c, x=150, y=1800, s=.80, rot=0, press=False):
    """From behind: legs, box, black cloth, and the pan for the flash. (x, y) is between its feet."""
    with c.at(x, y, s, rot):
        for q, b in ((-1, -150), (1, 150), (0, 14)):
            c.line([(q * 26, -420), (b, 0)], 21, bend=False), c.line([(q * 26, -420), (b, 0)], 9, .62, False)
        c.shape([(-46, -440), (46, -440), (40, -404), (-40, -404)], .30)
        c.shape([(-128, -690), (128, -690), (128, -440), (-128, -440)], .46)
        c.shape([(-96, -660), (96, -660), (96, -470), (-96, -470)], .78, 5)
        c.blob([(-140, -712), (0, -730), (140, -712), (158, -600), (150, -480), (96, -520), (60, -486), (0, -522), (-60, -486), (-96, -520), (-152, -480), (-158, -600)], .10)
        for a in (-80, 0, 78):
            c.swell([(a, -704), (a * 1.1, -620), (a * 1.15, -540)], 7, .34)
        c.line([(120, -700), (196, -840)], 13), c.line([(120, -700), (196, -840)], 5, .6)
        c.blob([(130, -838), (264, -850), (256, -884), (138, -874)], .60)
        c.hose((126, -560), (196, -530), 12, 10, .20), c.oval(204, -524, 17, 15, .86 if not press else WH, 5.5)


PLACE = dict(bear=(800, 1420, .80, True), hare=(570, 1430, .80, False), hog=(690, 1570, .86, False), mouse=(900, 1580, .60, True), fox=(452, 1560, .82, False))


def group(c, who=("hare", "bear", "fox", "hog", "mouse"), dx=0, **over):
    """Everybody in their places, best smiles; over gives anybody something else to do."""
    pose = dict(bear=dict(near=(-60, -170, 30), far=(150, -200, 20)), hare=dict(near=(-70, -100, 12), far=(110, -100, -12)), hog=dict(), mouse=dict(near=(-54, -130, 24), far=(66, -130, -24)), fox=dict(near=(-54, -120, 24), far=(66, -120, -24)))
    for n in who:
        o = dict(over.get(n, {}))
        x, y, s, f = PLACE[n]
        x, y, s, f = o.pop("x", x) + dx, o.pop("y", y), o.pop("s", s), o.pop("flip", f)
        shade(c, x, y + 4, 105 * s, .60)
        toon(c, n, x, y, s, flip=f, **{**dict(eye="pie", look=(.1, .05), mouth="smile"), **pose[n], **o})


def gap(c, x=452, y=1560, s=.82):
    """Where Fox ought to be."""
    with c.at(x, y, s):
        a = np.linspace(0, 2 * np.pi, 45)
        for i in range(0, 44, 2):
            p = [(118 * math.cos(a[j]), -210 + 214 * math.sin(a[j])) for j in (i, i + 1)]
            c.line(p, 12, WH, False), c.line(p, 5, .30, False)


def photo(c, x, y, w, rot, scene, k=1., cx=640, cy=1300):
    """A print with a deckled edge. scene is drawn at k, with (cx, cy) in its middle."""
    h = w * 1.06
    r = np.random.default_rng(int(w))
    with c.at(x, y, 1, rot):
        n = 26
        e = lambda a, b: [(a[0] + (b[0] - a[0]) * i / n + r.normal() * 2.2, a[1] + (b[1] - a[1]) * i / n + r.normal() * 2.2) for i in range(n)]
        q = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        c.shape([(a + 12, b + 16) for a, b in q], .08, 0)
        c.shape(sum((e(q[i], q[(i + 1) % 4]) for i in range(4)), []), WH, 5, .30)
        m = w * .07
        p = [(-w / 2 + m, -h / 2 + m), (w / 2 - m, -h / 2 + m), (w / 2 - m, h / 2 - 1.5 * m), (-w / 2 + m, h / 2 - 1.5 * m)]
        c.c.save(), c.path(p), c.c.clip(), c.c.translate(0, -m * .25), c.c.scale(k, k), c.c.translate(-cx, -cy)
        now, c.t = c.t, None                                         # nobody moves in a photograph
        scene(c)
        c.t = now
        c.c.restore()
        c.path(p), c.c.set_source_rgb(.2, .2, .2), c.c.set_line_width(4), c.c.stroke()


def table(c):
    wash(c, .20, .34)
    glow(c, 540, 930, 760, .30)


def spine(c, x, y, a, s=1.):
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    p = np.array([x, y], float)
    c.shape(np.array([p, p + d * 46 * s + n * 9 * s, p + d * 46 * s - n * 9 * s]), .10, 2.6, .92)


def tick(c, *at):
    for x, y, r in at:
        c.text("tick", x, y, 82, .08)
        c.line([(x - 70, y + 18), (x + 62, y + 14)], 4, .3, False)


def p1(c):
    garden(c), group(c, ("hare", "bear", "hog", "mouse"), hare=dict(eye="shut"), hog=dict(eye="shut", mouth="open"), bear=dict(eye="shut"))
    with c.at(452, 1716, 1.15, -6):                                  # and, from somewhere below, a tail
        c.blob([(-14, 60), (-34, -20), (-72, -100), (-70, -190), (-28, -262), (54, -346), (70, -270), (78, -180), (58, -90), (26, -10), (22, 60)], .52)
        c.blob([(-28, -262), (54, -346), (70, -270), (78, -218), (50, -238), (22, -212), (-6, -238), (-40, -226)], WH, 5)
    for x, a in ((356, -1), (590, 1)):
        c.swell([(x, 1610), (x + 14 * a, 1576), (x + 40 * a, 1560)], 7)


def p2(c):
    garden(c, "o")
    ow = dict(eye="wide", mouth="o", look=(0, 0))
    group(c, hare=dict(ow, ears="fly"), bear=dict(ow, mouth="teeth"), fox=dict(ow, mouth="teeth"), mouse=dict(ow), hog=dict(eye="shut", mouth="smile", bald=True, near=(-28, -56, -40, "open", -30), far=(60, -52, 40, "open", 200)))
    r = np.random.default_rng(3)
    for x, y, a, n in ((800, 1230, 120, 8), (570, 1310, 62, 4), (440, 1430, 66, 6), (905, 1480, 46, 4), (820, 1040, 80, 5), (585, 1120, 60, 3), (440, 1250, 56, 3)):
        for _ in range(n):
            t = r.random() * 2 * math.pi
            u, v = x + a * .8 * math.cos(t), y + a * .8 * math.sin(t)
            spine(c, u, v, math.atan2(v - 1470, u - 690) + r.normal() * .3, 1.55)


def p3(c):
    wash(c, .62, .92, 1200)
    toon(c, "hare", 1010, 1290, .8, flip=True, rot=30, eye="wide", mouth="o", ears="up")
    whale(c, 420, 1990, 2.55, eye="shut", mouth="smile", near=(-40, -100, -40), far=(200, -90))
    c.hose((196, 1010), (268, 946), 10, 22, .20), c.mitt(268, 946, 1.1, -50, "open")


def heap(c, laugh=True, shook=lambda k: 0., moods=None):
    """shook(k) is how far k-th of them is bouncing; moods, by name, for before they all see it."""
    def e(n):
        return (moods or {}).get(n) or (dict(eye="shut", mouth="open") if laugh else dict(eye="wide", mouth="o"))
    b = lambda k: dict(sy=1 + .05 * shook(k), sx=1 - .025 * shook(k))
    shade(c, 640, 1600, 400, .60)
    whale(c, 640, 1500, .92, rot=-5, near=(-190, -260, 30, "open"), far=(290, -270, -30, "open"), **b(0), **e("whale"))
    toon(c, "bear", 850, 1590, .74, flip=True, rot=14, near=(20, -190, -30, "open", 20), far=(160, -250, 20, "open"), feet=((110, -20, -40), (30, 0, -30)), **b(1), **e("bear"))
    toon(c, "hare", 640, 1590, .70, rot=-8, near=(-10, -150, -30, "open", 20), far=(100, -140, 20), feet=((96, -16, -44), (0, 0, -34)), ears="droop", **b(2), **e("hare"))
    toon(c, "fox", 440, 1600, .78, rot=-16, near=(20, -150, -30, "open", 20), far=(110, -260, 20, "open"), feet=((110, -30, -44), (20, -4, -34)), **b(3), **e("fox"))
    toon(c, "hog", 750, 1650, .74, rot=-22, bald=True, near=(-90, -170, 20, "open"), far=(120, -180, -20, "open"), feet=((70, -40, -40), (-10, -20, -30)), **b(4), **e("hog"))
    toon(c, "mouse", 560, 1676, .56, flip=True, rot=20, near=(20, -150, -30, "open", 20), far=(110, -260, 20, "open"), feet=((100, -30, -44), (10, -4, -34)), **b(5), **e("mouse"))


def p4(c):
    garden(c), heap(c)
    snail(c, -120, 2150, 3.1, eye="pie", look=(.36, -.1), mouth="smile")


def frame(c, x, y, w, rot, scene, k, cx, cy, m=26):
    h = w * 1.06
    with c.at(x, y, 1, rot):
        c.line([(-w * .3, -h / 2), (0, -h / 2 - 60), (w * .3, -h / 2)], 4, bend=False), c.oval(0, -h / 2 - 62, 8, 8, .2, 4)
        q = lambda d: [(-w / 2 - d, -h / 2 - d), (w / 2 + d, -h / 2 - d), (w / 2 + d, h / 2 + d), (-w / 2 - d, h / 2 + d)]
        c.shape([(a + 12, b + 18) for a, b in q(m)], .34, 0), c.shape(q(m), .30), c.shape(q(m * .45), .56, 4)
        c.c.save(), c.path(q(0)), c.c.clip(), c.c.scale(k, k), c.c.translate(-cx, -cy)
        now, c.t = c.t, None
        scene(c)
        c.t = now
        c.c.restore(), c.path(q(0)), c.c.set_source_rgb(.1, .1, .1), c.c.set_line_width(5), c.c.stroke()


def wall(c):
    wash(c, .60, .74)
    for x in range(-20, W, 90):
        c.shape([(x, -20), (x + 34, -20), (x + 34, 1560), (x, 1560)], .70, 0)
    frame(c, 540, 930, 690, -2, p4, .82, 560, 1300, 32)
    for x, r, p, k, cx, cy in ((210, 4, p1, .32, 640, 1300), (540, -5, p2, .32, 640, 1300), (870, 3, p3, .29, 600, 1240)):
        frame(c, x, 300, 216, r, p, k, cx, cy, 14)
    c.shape([(-20, 1560), (W + 20, 1560), (W + 20, H), (-20, H)], .46), c.shape([(-20, 1530), (W + 20, 1530), (W + 20, 1566), (-20, 1566)], .92)
