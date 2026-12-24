"""The Snore: the cast, the tree they live in, and Grandma's window. Everything here is cut once, by name, in CUT."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter
from chalkshorts import FONT
from chalkshorts.paper import CREAM, INK, TAU, Cut, bez, box, circle, letters, over, pil, sheet, smooth, stamp, strip
from chalkshorts.paper_cast import CAST, bear, crescent, flake, full, grandma, hanger, hare, land, mouse, pot, snail, star
from score import A0, AGAIN, B, BANG, C0, D0, E0, F0, G0, GR, H0, LUL, Q, SHOT1, SHOT2, SHOT3

# ---------- the cast ----------
def sleeper(k):
    """Asleep, no arms: k is z, in, out, itch or smile. Feet at (290, 540), as in bite.py."""
    c = Cut(580, 570)
    c.glue(bear("strain" if k == "itch" else "shut", False), 0, 0, sh=None)
    if k == "in":
        c.add(circle(290, 306, 33, 36), "#5A1F24", "#6E2A2E", rim=2, sh=(1, 2, .3)).add(circle(290, 324, 20, 13), "#E2706A", sh=None)
    elif k == "out":
        c.add(circle(290, 300, 19, 17), "#E3C09B", "#EFD5B6", rim=1.5, sh=(2, 3, .3)).add(circle(290, 300, 9, 9), "#5A1F24", sh=None)
    return c.done()


def eyes_only(n):
    """For the dark: two eyes on a sheet the size of their owner."""
    size, spots, r = dict(mouse=((300, 330), ((128, 200), (172, 200)), 11), hog=((340, 280), ((145, 190), (195, 190)), 12), hare=((380, 530), ((160, 306), (220, 306)), 14), fox=((340, 440), ((134, 228), (216, 228)), 13))[n]
    return Cut(*size).eyes(spots, r, "wow").done()


def cap(i):
    """A nightcap; the brim's middle is at (100, 170)."""
    a, b, d = (("#C8362F", "#DB5140", "#FFFFFF"), ("#2F7F86", "#459499", "#FFE093"), ("#7A4B86", "#8E5F9A", "#F4A6B7"), ("#F0B13C", "#F6C25C", "#FFFFFF"))[i]
    c = Cut(240, 200)
    c.add(smooth([(56, 168), (62, 122), (92, 86), (136, 74), (182, 92), (204, 126), (188, 130), (158, 112), (142, 126), (146, 168)]), a, b, rim=2)
    c.line([(64, 138), (104, 128), (143, 136)], 9, d, sh=(1, 1, .2))
    c.add(circle(197, 138, 17), "#FFFFFF", "#EEF3F8", rim=1.5, tear=1.6)
    return c.line([(48, 168), (100, 174), (154, 168)], 21, "#FFFFFF", tear=1.4, rim=1.5).done()


CAPS = dict(bear=(290, 150, 1.25, 0), hare=(190, 256, .8, 1), hog=(170, 118, .72, 2), fox=(170, 164, .82, 3), mouse=(150, 160, .5, 0), whale=(860, 138, 2.0, 1))


# ---------- the tree ----------
def trunk():
    """Drawn with its corner at (-80, 480) on the page."""
    S = (1240, 1260)
    o = np.array([80, -480])
    g = np.zeros((S[1], S[0], 4), np.float32)
    for l, w in ((((150, 900), (40, 820), (-40, 700), (-90, 610)), 54), (((930, 880), (1030, 800), (1090, 690), (1150, 640)), 50), (((400, 640), (330, 560), (250, 520), (180, 500)), 30), (((690, 640), (770, 560), (850, 530), (930, 500)), 30)):
        q = bez(np.array(l, float)) + o
        over(g, sheet(S, strip(q, np.linspace(w, w * .4, 60)), "#5C4038", "#6E4E43", 2001 + w, tear=1.4, rim=3), (6, 8, .3))
        over(g, sheet(S, strip(q[6:] - (0, w * .28), np.linspace(w * .5, w * .25, 54)), "#FFFFFF", "#E6EEF6", 2101 + w, tear=1.6, rim=1.5), (2, 4, .3))
    body = smooth([(20, 1680), (78, 1560), (96, 1300), (98, 1000), (112, 820), (232, 764), (318, 636), (430, 574), (540, 560), (650, 574), (762, 636), (848, 764), (968, 820), (982, 1000), (984, 1300), (1002, 1560), (1060, 1680), (540, 1700)]) + o
    over(g, sheet(S, body, "#6A4A3C", "#7C5B4A", 2010, tear=2, rim=5), (12, 16, .4))
    r = np.random.default_rng(3)
    for k in range(26):
        s = 1 if k % 2 else -1
        x, y, L = 540 + s * (414 + 18 * r.random()), 860 + 640 * r.random(), 60 + 90 * r.random()
        u = np.linspace(0, 1, 16)
        over(g, sheet(S, strip(np.c_[x + 4 * np.sin(u * 5), y + L * u] + o, 4.5 * np.sin(np.pi * u) + .6), "#54392E", None, 2020 + k, tear=.5), (1, 2, .2))
    top = np.array([(214, 790), (300, 652), (424, 580), (540, 562), (656, 580), (780, 652), (866, 790)], float)
    l = np.vstack([bez(np.array([top[i], top[i] * .67 + top[i + 1] * .33, top[i] * .33 + top[i + 1] * .67, top[i + 1]]), 20) for i in range(6)]) + o
    over(g, sheet(S, strip(l - (0, 8), 40 + 9 * np.sin(np.arange(len(l)) / 5)), "#FFFFFF", "#E6EEF6", 2060, tear=2, rim=2), (5, 8, .35))
    return pil(g)


def chamber(w, h, a, b, seed, boards=True):
    """A room cut into the trunk: papered walls and a floor."""
    g = np.zeros((h + 40, w + 40, 4), np.float32)
    S = (w + 40, h + 40)
    r = 60
    p = smooth([(20, h), (20, 20 + r), (20 + r * .4, 20 + r * .4), (20 + r, 20), (20 + w / 2, 16), (w - r + 20, 20), (w + 20 - r * .4, 20 + r * .4), (w + 20, 20 + r), (w + 20, h), (20 + w * .7, h + 12), (20 + w * .3, h + 12)])
    over(g, sheet(S, p, a, a, seed, tear=1.4, rim=4), None)
    m = g[..., 3:].copy()
    over(g, stamp(S, [box(30 + 58 * k, 0, 26, h) for k in range(w // 58 + 1)], b, b, seed + 1) * m, None)
    if boards:
        over(g, sheet(S, box(0, h - 22, w + 40, 60), "#9C6A4A", "#AC7A58", seed + 2, tear=1, rim=2.5) * m, (0, 4, .3))
    e = gaussian_filter(1 - m[..., 0], 13) * m[..., 0]               # it is cut into the wood, so the edge throws a shadow inward
    g[..., :3] *= (1 - .75 * np.roll(e, (9, 6), (0, 1)))[..., None]
    return pil(g)


def headboard(w, h, a, b):
    c = Cut(w + 40, h + 40)
    c.add(smooth([(20, h + 30), (20, 80), (30, 50), (w * .28, 40), (w / 2 + 20, 14), (w * .72 + 40, 40), (w + 10, 50), (w + 20, 80), (w + 20, h + 30)]), a, b, rim=3)
    for x in (30, w + 10):
        c.add(circle(x, 50, 15), b, a, rim=1.5)
    return c.done()


def pillow(w, h, stripe="#BFD3E6"):
    c = Cut(w + 40, h + 40)
    X, Y = w / 2 + 20, h / 2 + 20
    c.add(smooth([(16, 18), (X, 30), (w + 24, 18), (w + 14, Y), (w + 24, h + 22), (X, h + 10), (16, h + 22), (26, Y)]), "#FFFFFF", "#EDF2F8", rim=2.5, tear=1.2)
    for k in (-.3, 0, .3):
        c.line([(X + k * w, 42), (X + k * w, h - 2)], max(3, w * .022), stripe, sh=None)
    return c.done()


def quilt(w, h, cols, n):
    """Patchwork, its top edge at y 20."""
    S = (w + 40, h + 50)
    x = np.linspace(12, w + 28, 60)
    g = np.zeros((S[1], S[0], 4), np.float32)
    over(g, sheet(S, np.r_[np.c_[x, 22 + 7 * np.sin(x / w * 9)], np.c_[x, h + 26 + 5 * np.sin(x / 31)][::-1]], cols[0], cols[0], 2200 + w, tear=1.4, rim=3), None)
    m = g[..., 3:].copy()
    q = w / n
    for i, col in enumerate(cols[1:]):
        over(g, stamp(S, [box(20 + q * a + 4, 58 + q * b_ + 4, q - 8, q - 8) for a in range(n) for b_ in range(int(h // q) + 1) if (a + 2 * b_) % 3 == i], col, col, 2300 + w + i) * m, (1, 2, .2))
    over(g, sheet(S, strip(np.c_[x, 36 + 7 * np.sin(x / w * 9)], 30), "#FFFFFF", "#EEF3F8", 2400 + w, tear=1, rim=1.5), (2, 4, .3))
    return pil(g)


def feather():
    c = Cut(110, 260)
    c.add(smooth([(56, 14), (84, 60), (88, 120), (70, 176), (52, 190), (32, 160), (26, 100), (36, 46)]), "#FFFFFF", "#E9EFF6", rim=2, tear=1.6)
    return c.line([(56 - 6 * math.sin(t * 3), 30 + 216 * t) for t in np.linspace(0, 1, 20)], 5, "#B9C6D6", sh=None).done()


def muffler():
    """A pillow, worn as a hat, by someone who has had enough. The middle of her face is at (280, 270)."""
    a = np.linspace(math.pi * 1.06, math.pi * 1.94, 60)
    l = np.c_[280 + 186 * np.cos(a), 250 + 176 * np.sin(a)]
    l = np.r_[[(98, 330), (96, 280)], l, [(464, 280), (462, 330)]]
    c = Cut(560, 440)
    c.line(l, 104, "#FFFFFF", tear=1.4, rim=3, sh=(6, 9, .4))
    for k in (12, 24, 32, 40, 52):
        d = l[k + 1] - l[k - 1]
        n = np.array([-d[1], d[0]]) / np.hypot(*d)
        c.line([l[k] - n * 44, l[k] + n * 44], 8, "#BFD3E6", sh=None)
    return c.done()


def picture():
    return Cut(170, 150).add(box(20, 20, 130, 106), "#C98F5C", "#D6A070", rim=2).add(box(34, 34, 102, 78), "#BFE3EA", sh=None).add([(40, 110), (76, 62), (100, 92), (112, 78), (132, 110)], "#7FA79B", sh=None).done()


NIGHT = "#0F1840"
G2, YEL = "#22305E", "#FFE093"
WORDS = [("Bear went to sleep", .5, BANG - .15, 540, 330, 124, CREAM, 10, G2), ("for the winter.", A0 + 2 * B, BANG - .15, 540, 462, 124, CREAM, 10, G2), ("Nobody else did.", BANG + .95, C0 - .15, 540, 400, 130, YEL, 10, G2),
         ("They tried a pillow.", C0 + .1, SHOT1 - .1, 540, 400, 118, CREAM, 10, G2), ("They tried", D0 + .1, SHOT2 - .1, 540, 330, 124, CREAM, 10, G2), ("a bigger pillow.", D0 + .7, SHOT2 - .1, 540, 462, 128, CREAM, 10, G2),
         ("They tried Whale.", E0 + .1, SHOT3 - .1, 540, 400, 128, YEL, 10, G2), ("And then it stopped.", F0 + .5, F0 + 3.2, 540, 400, 118, CREAM, 10, G2), ("At last.", F0 + 3.4, F0 + 5.9, 540, 400, 130, CREAM, 10, G2),
         ("It was very quiet.", G0 + .75, G0 + 4.2, 540, 400, 118, CREAM, 10, G2), ("Too quiet.", G0 + 5.1, H0 - .15, 540, 400, 130, YEL, 10, G2), ("So they fixed it.", H0 + .3, H0 + 2.15, 540, 400, 124, CREAM, 10, G2),
         ("And everybody slept", LUL, GR - .3, 540, 330, 118, CREAM, 10, G2), ("until spring.", LUL + 6 * Q, GR - .3, 540, 462, 124, CREAM, 10, G2), ("Except Grandma.", GR + 1.75, None, 540, 370, 134, YEL, 11, G2)]
BLUE, GREEN, PINK, MUST = ("#5F86B8", "#F6E9D2", "#E2706A", "#7FA3CC"), ("#6BB478", "#F6E9D2", "#F0B13C", "#8CC98F"), ("#D9788A", "#F6E9D2", "#7A4B86", "#E89AA6"), ("#D9962E", "#F6E9D2", "#2F7F86", "#E8B253")


# ---------- next door ----------
def wall():
    S = (1240, 2100)
    g = np.zeros((S[1], S[0], 4), np.float32)
    over(g, sheet(S, box(0, 0, *S), "#F6E3C2", "#F9ECD3", 1100, tear=0), None)
    r = np.random.default_rng(8)
    br = [box(r.random() * 1150, r.random() * 2050, 74, 27) for _ in range(46)]
    over(g, stamp(S, br, "#E9CBA0", "#EED6B2", 1101), (2, 3, .2))
    return pil(g)


def window():
    """The open window, 700 wide: the glow behind her. Its sill is at y 900."""
    c = Cut(1080, 1040)
    c.add(box(170, 40, 740, 870), "#FFD98A", "#FFE6AE", rim=3)
    c.add(box(190, 150, 170, 120), "#E9B872", sh=(2, 3, .2)).add(box(206, 166, 138, 88), "#BFD9D2", sh=None)     # a picture
    c.add([(214, 254), (262, 196), (296, 232), (318, 210), (344, 254)], "#7FA79B", sh=None)
    return c.done()


def frame():
    c = Cut(1080, 1040)
    for b in (box(150, 20, 780, 44), box(150, 20, 44, 900), box(886, 20, 44, 900)):
        c.add(b, "#FFFFFF", "#F1EADC", rim=2, sh=(5, 7, .35))
    for s in (0, 1):
        x = 12 if not s else 936
        c.add(box(x, 30, 132, 880), "#2F7F86", "#459499", rim=2.5, sh=(8, 10, .4))
        for k in range(11):
            c.add(box(x + 18, 60 + 76 * k, 96, 44), "#256B72", sh=None, tear=.7)
    return c.done()


def sill():
    c = Cut(1080, 260)
    c.add(box(90, 40, 900, 70), "#FFFFFF", "#F1EADC", rim=2.5, sh=(8, 12, .45)).add(box(130, 108, 820, 26), "#D9CBB2", sh=None)
    return c.done()


SNOW = [lambda: flake(780, 22), lambda: flake(781, 26), lambda: flake(783, 18)]
CUT = dict(
    night=lambda: full(1300, 2300, "#16224A", "#1E2D5C", 172, ("#4A4A7C", 700, 1500)), moon=crescent, star0=lambda: star(132), star1=lambda: star(133, 38), hill1=lambda: land("#5C6CA4", "#6C7CB2", 1860, 60), hill2=lambda: land("#46558C", "#54639A", 1861, 90),
    snow=lambda: land("#D3DEF2", "#E4ECF8", 1862, 9), trunk=trunk,
    attic=lambda: chamber(360, 168, "#C9DDE8", "#D6E6EF", 2070), mid=lambda: chamber(790, 284, "#F3D3A2", "#F7DEB6", 2080), low=lambda: chamber(790, 462, "#BFD9C4", "#CBE2CF", 2090),
    head0=lambda: headboard(560, 300, "#8A5A3C", "#9C6A4A"), head1=lambda: headboard(214, 150, "#8A5A3C", "#9C6A4A"), pil0=lambda: pillow(400, 170), pil1=lambda: pillow(180, 92), big=lambda: pillow(600, 350, "#F4B9A8"), one=lambda: pillow(260, 150, "#F4B9A8"),
    q0=lambda: quilt(600, 214, BLUE, 8), q1=lambda: quilt(230, 100, GREEN, 5), q2=lambda: quilt(230, 100, PINK, 5), q3=lambda: quilt(230, 100, MUST, 5), q4=lambda: quilt(230, 100, BLUE, 5), feather=feather, muffler=muffler, picture=picture,
    **{f"cap{k}": (lambda k=k: cap(k)) for k in range(4)}, **{f"z{k}": (lambda k=k: letters("Z", FONT, 190, ("#FFE093", "#F4A6B7", "#BFE3EA")[k], 9, G2, seed=60 + k)[0]) for k in range(3)},
    **{f"bear-{k}": (lambda k=k: sleeper(k)) for k in ("z", "in", "out", "itch")}, **{f"hare-{m}": (lambda m=m: hare(m, False)) for m in ("open", "shut", "wow")}, **{f"mouse-{m}": (lambda m=m: mouse(m, False)) for m in ("open", "shut", "wow")},
    **{f"up-hare-{m}": (lambda m=m: hare(m)) for m in ("open", "wow")}, **{f"up-mouse-{m}": (lambda m=m: mouse(m)) for m in ("open", "wow")}, **{f"{n}-{m}": (lambda n=n, m=m: CAST[n][0](m)) for n in ("hog", "fox", "whale") for m in ("open", "shut", "wow")}, **{f"eyes-{n}": (lambda n=n: eyes_only(n)) for n in ("mouse", "hog", "hare", "fox")},
    **{"hang-wow": lambda: hanger("wow"), "hang-shut": lambda: hanger("shut"), "snail": lambda: snail("shut")}, **{f"snow{k}": SNOW[k] for k in range(3)},
    wall=wall, window=window, frame=frame, sill=sill, pot0=lambda: pot("#E2462F", "#EF6A50", 1300), pot1=lambda: pot("#F4A6B7", "#F8BFCB", 1350), gran=lambda: grandma("awake"), granblink=lambda: grandma("blink"))
