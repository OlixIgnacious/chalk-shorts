"""The paper cast and its scenery. Each function cuts one piece and returns a sprite; put them in a film's cuts by name.

Everyone faces us. mode is open, shut, wow or strain. CAST says where the feet are on the sheet, and how tall each one is.
"""
import math
import numpy as np
from .paper import CREAM, INK, TAU, Cut, bez, box, circle, over, pil, sheet, stamp, strip
from .shapes import smooth

SEA = ["#A9D3C3", "#86C0B6", "#62AAA8", "#459499", "#317F8A", "#246B7C", "#1C586D", "#16455C", "#10344A"]
WHALE, WHALE2, BELLY = "#24345E", "#33507F", "#BFD3D6"
FOX, SCARF = "#E5793A", "#C8362F"
SKIN, SKIN2, HAIR, GREY, DRESS, BLUSH = "#B9784F", "#C68A62", "#2A1D24", "#D9D5DC", "#F0B13C", "#D9705A"
PAPER, CORAL, CORAL2, DEEP = "#FFF8E8", "#F0654A", "#F78A6E", "#CF4A34"
AW, AH, AX, AY = 1000, 640, 40, 900                                  # the sheet the arms are cut on, and where it sits on the page
HOG = "#8F6652"


# ---------- characters ----------
def mouse(mode="open", arms=True, full=False):
    """Feet at (150, 300), hands at the top of its head, y 150."""
    A, B, PINK = "#A79DB6", "#BDB4CA", "#EDA59B"
    c = Cut(300, 330)
    c.line([(150 + 95 * t + 18 * math.sin(t * 5), 282 - 60 * t * t - 14 * math.sin(t * 6)) for t in np.linspace(0, 1, 40)], np.linspace(11, 4, 40), PINK)
    if arms:
        for s in (-1, 1):
            c.line([(150 + s * (34 + 30 * t), 250 - 96 * t) for t in np.linspace(0, 1, 20)], 19, A, tear=.8, rim=1.5)
    c.add(smooth([(150, 212), (190, 240), (196, 280), (168, 300), (132, 300), (104, 280), (110, 240)]), A, B, rim=2)
    c.add(smooth([(150, 236), (172, 256), (170, 288), (150, 294), (130, 288), (128, 256)]), CREAM, "#F1E3CB", sh=(1, 2, .2))
    for s in (-1, 1):
        c.add(circle(150 + s * 18, 299, 17, 8), PINK, sh=(1, 2, .25))
        c.add(circle(150 + s * 47, 164, 33), A, B, rim=2).add(circle(150 + s * 47, 166, 21), PINK, "#F3B9AD", sh=(1, 2, .25))
    c.add(smooth([(150, 156), (190, 176), (202, 208), (178, 232), (150, 240), (122, 232), (98, 208), (110, 176)]), A, B, rim=2)
    if full:
        for s in (-1, 1):
            c.add(circle(150 + s * 40, 215, 31, 26), B, "#CEC6D8", rim=1.5)
    for s in (-1, 1):
        for k in (-1, 0, 1):
            c.line([(150 + s * 26, 218 + k * 3), (150 + s * 82, 214 + k * 11)], 2.2, "#5E5570", sh=None)
        c.add(circle(150 + s * 32, 218, 9, 6), PINK, sh=None, tear=.4)
    c.eyes([(128, 200), (172, 200)], 9, mode)
    c.add(circle(150, 216, 8, 6), "#D86F6B", sh=(1, 1, .2), tear=.3)
    if full:
        c.line([(138, 230), (146, 234), (154, 234), (162, 230)], 3, INK, sh=None)
    elif not arms:
        for s in (-1, 1):
            c.line([(150 + s * 36, 248), (150 + s * 20, 262)], 15, A, tear=.6, rim=1)
    if not arms and full:
        for s in (-1, 1):
            c.line([(150 + s * 36, 252), (150 + s * 14, 262)], 15, A, tear=.6, rim=1)
    return c.done()


def hedgehog(mode="open", spines=True):
    """Feet at (170, 250), top of the spines y 120 less the points. Without spines, the face alone, to lay over something."""
    c = Cut(340, 280)
    for r0, r1, n, a, b, cy in ((92, 132, 23, "#5A3C32", "#6E4B3D", 158), (78, 112, 19, "#7A5444", "#8F6652", 164))[:2 if spines else 0]:
        k = np.arange(2 * n) * np.pi / n
        r = np.where(np.arange(2 * n) % 2, r0, r1)
        c.add(np.c_[170 + np.cos(k) * r * 1.08, np.minimum(cy + np.sin(k) * r * .92, 248)], a, b, rim=1.6)
    c.add(smooth([(170, 132), (222, 158), (232, 204), (204, 240), (170, 247), (136, 240), (108, 204), (118, 158)]), "#F2D8B4", "#F8E6CB", rim=1.5)
    for s in (-1, 1):
        if spines:
            c.add(circle(170 + s * 48, 150, 15), "#8F6652", "#7A5444", sh=(2, 2, .3))
        c.add(circle(170 + s * 38, 211, 11, 8), "#EDA59B", sh=None, tear=.5)
        c.add(circle(170 + s * 26, 249, 20, 9), "#8F6652", sh=(1, 2, .25))
    c.eyes([(145, 190), (195, 190)], 9.5, "open" if mode == "cold" else mode)
    if mode == "cold":
        for s in (-1, 1):
            c.line([(170 + s * 38, 174), (170 + s * 16, 166)], 4, INK, sh=None)
    c.add(circle(170, 209, 12, 10), INK, "#3A2C36", sh=(1, 2, .25), tear=.4)
    c.line([(156, 229), (162, 225), (168, 230), (174, 225), (180, 230), (185, 226)] if mode == "cold" else [(158, 226), (166, 230), (174, 230), (182, 226)], 3, INK, sh=None)
    return c.done()


def hare(mode="open", arms=True):
    """Feet at (190, 500), top of the head y 250."""
    A, B, PINK = "#CDB899", "#DCCBB0", "#EDA59B"
    c = Cut(380, 530)
    for s in (-1, 1):
        ear = lambda k: [(190 + s * (30 + 8 * k), 285), (190 + s * (52 - 0 * k), 180 + 20 * k), (190 + s * (100 - 3 * k), 70 + 26 * k), (190 + s * (124 - 4 * k), 62 + 30 * k), (190 + s * (122 - 12 * k), 140 + 6 * k),
                         (190 + s * (88 - 8 * k), 282)]
        c.add(smooth(ear(0)), A, B, rim=2).add(smooth(ear(1)), PINK, "#F3B9AD", sh=(1, 2, .2))
        if arms:
            c.line([(190 + s * (60 + 52 * t), 400 - 150 * t) for t in np.linspace(0, 1, 20)], 30, A, tear=.8, rim=1.5)
    c.add(smooth([(190, 352), (252, 392), (268, 456), (236, 498), (144, 498), (112, 456), (128, 392)]), A, B, rim=2)
    c.add(smooth([(190, 380), (224, 410), (226, 466), (190, 484), (154, 466), (156, 410)]), CREAM, "#F1E3CB", sh=(1, 2, .2))
    for s in (-1, 1):
        c.add(circle(190 + s * 38, 498, 38, 14), B, A, rim=1.5)
    c.add(smooth([(190, 250), (242, 268), (266, 314), (248, 358), (190, 378), (132, 358), (114, 314), (138, 268)]), A, B, rim=2)
    c.add(smooth([(190, 318), (226, 332), (222, 360), (190, 368), (158, 360), (154, 332)]), CREAM, "#F6E9D2", sh=(1, 2, .2))
    for s in (-1, 1):
        c.add(circle(190 + s * 54, 338, 13, 9), PINK, sh=None, tear=.5)
    c.add([(180, 350), (200, 350), (199, 372), (181, 372)], "#FFFFFF", "#F4EEE0", sh=(1, 2, .3), tear=.4)
    c.eyes([(160, 306), (220, 306)], 11, mode)
    c.add(smooth([(178, 330), (190, 326), (202, 330), (190, 342)]), "#D86F6B", sh=(1, 1, .2), tear=.4)
    return c.done()


def bear(mode="open", arms=True):
    """Feet at (290, 540), top of the head y 140."""
    A, B = "#7E5138", "#94644A"
    c = Cut(580, 570)
    for s in (-1, 1) if arms else ():
        c.line([(290 + s * (130 + 62 * math.sin(t * 2.2)), 390 - 262 * t) for t in np.linspace(0, 1, 30)], np.linspace(78, 60, 30), A, tear=1, rim=2)
    c.add(smooth([(290, 280), (420, 330), (470, 440), (424, 536), (156, 536), (110, 440), (160, 330)]), A, B, rim=2.5)
    c.add(smooth([(290, 336), (370, 372), (386, 462), (290, 516), (194, 462), (210, 372)]), "#C99A73", "#D8B08C", sh=(2, 3, .25))
    for s in (-1, 1):
        c.add(circle(290 + s * 112, 530, 66, 26), A, B, rim=2).add(circle(290 + s * 112, 534, 34, 13), "#C99A73", sh=(1, 2, .2))
        c.add(circle(290 + s * 98, 168, 40), A, B, rim=2).add(circle(290 + s * 98, 171, 23), "#C99A73", sh=(1, 2, .25))
    c.add(smooth([(290, 140), (378, 162), (420, 236), (388, 316), (290, 342), (192, 316), (160, 236), (202, 162)]), A, B, rim=2.5)
    c.add(smooth([(290, 236), (346, 256), (350, 300), (290, 326), (230, 300), (234, 256)]), "#E3C09B", "#EFD5B6", sh=(2, 3, .3))
    for s in (-1, 1):
        c.add(circle(290 + s * 90, 268, 20, 14), "#D9826F", sh=None, tear=.6)
    c.eyes([(238, 222), (342, 222)], 13, mode)
    c.add(smooth([(264, 256), (290, 248), (316, 256), (290, 280)]), INK, "#3A2C36", sh=(1, 2, .3), tear=.5)
    c.line([(272, 296), (283, 303), (297, 303), (308, 296)], 4.5, INK, sh=None)
    return c.done()


def fox_body():
    S = (260, 300)
    g = np.zeros((300, 260, 4), np.float32)
    over(g, sheet(S, smooth([(40, 262), (22, 190), (36, 128), (62, 96), (74, 130), (70, 180), (84, 240)]), FOX, "#F09552", 61, tear=1.1, rim=2), None)
    over(g, sheet(S, smooth([(33, 142), (62, 94), (75, 128), (56, 142)]), CREAM, None, 62, tear=1.4), (1, 1, .2))
    over(g, sheet(S, smooth([(130, 110), (172, 150), (186, 230), (176, 290), (84, 290), (74, 230), (88, 150)]), FOX, "#EE8B49", 63, tear=1, rim=2), (4, 5, .4))
    over(g, sheet(S, smooth([(142, 150), (166, 190), (164, 250), (134, 262), (118, 215), (124, 170)]), CREAM, "#F3E3C6", 64, tear=.9), (1, 2, .2))
    return pil(g)


def fox_head(shut):
    S = (300, 280)
    g = np.zeros((280, 300, 4), np.float32)
    for s, p in enumerate(([(72, 128), (74, 26), (140, 84)], [(166, 84), (236, 26), (232, 128)])):
        over(g, sheet(S, p, FOX, "#D9692C", 71 + s, tear=.9, rim=2), (3, 3, .3))
        q = np.mean(p, 0) + (np.array(p) - np.mean(p, 0)) * .52
        over(g, sheet(S, q, "#5A2A25", "#7A3A2E", 73 + s, tear=.6), (1, 1, .25))
    over(g, sheet(S, smooth([(152, 70), (214, 92), (252, 142), (232, 186), (158, 236), (80, 186), (52, 142), (92, 92)]), FOX, "#F0914C", 75, tear=1, rim=2), (4, 4, .35))
    for s, p in enumerate(([(56, 148), (108, 146), (150, 190), (157, 233), (112, 212), (78, 186)],
                           [(249, 148), (200, 146), (163, 190), (157, 233), (202, 212), (234, 186)])):
        over(g, sheet(S, smooth(p), CREAM, "#F6E6CC", 77 + s, tear=.8), (1, 2, .2))
    for s, ex in enumerate((116, 198)):
        if shut:
            t = np.linspace(-1, 1, 24)
            over(g, sheet(S, strip(np.c_[ex + t * 13, 152 - 7 * (1 - t * t)], 5), "#2A1518", None, 81 + s, tear=.3), None)
        else:
            over(g, sheet(S, circle(ex, 150, 9.5, 11.5), "#2A1518", None, 81 + s, tear=.3), (1, 1, .2))
            over(g, sheet(S, circle(ex - 3, 145.5, 3.2), "#FFFFFF", None, 83 + s, tear=.1), None)
    over(g, sheet(S, smooth([(142, 212), (158, 207), (174, 212), (158, 229)]), "#2A1518", None, 85, tear=.5), (1, 2, .3))
    return pil(g)


def fox_scarf():
    S = (240, 160)
    g = np.zeros((160, 240, 4), np.float32)
    t = np.linspace(0, 1, 60)
    over(g, sheet(S, strip(np.c_[190 - t * 150, 62 + 13 * np.sin(t * 7)], 21 + t * 9), "#1F4E6B", "#2F7F86", 91, tear=1, rim=1.5), None)
    return pil(g)


def fox(mode="open"):
    """Feet at (170, 420), top of the head y 156."""
    c = Cut(340, 440)
    c.glue(fox_body(), 40, 130).glue(fox_scarf(), -14 + 60, 200, sh=(3, 3, .3)).glue(fox_head(mode == "shut"), 18, 78)
    if mode == "wow":
        c.eyes([(134, 228), (216, 228)], 11, "wow")
    return c.done()


def whale_body():
    """Facing right. Body, pale throat with pleats, a fin, and freckles like stars."""
    S = (1500, 1000)
    g = np.zeros((S[1], S[0], 4), np.float32)
    body = smooth([(1395, 470), (1330, 300), (1160, 185), (930, 130), (680, 140), (430, 215), (210, 350), (60, 540),
                   (40, 800), (300, 960), (800, 980), (1180, 900), (1360, 700)])
    b = sheet(S, body, WHALE, WHALE2, 11, rim=6, tear=2.2, pool=.4)
    over(g, b, None)
    belly = smooth([(1393, 418), (1300, 452), (1180, 440), (1040, 478), (880, 610), (700, 975), (1100, 985), (1290, 830), (1380, 640)])
    bl = sheet(S, belly, BELLY, "#DCE4DA", 12, rim=4, tear=1.6)
    bl *= np.minimum(1, b[..., 3:])
    over(g, bl, (5, 6, .4))
    for j in range(7):                                # throat pleats
        t = np.linspace(0, 1, 50)
        x0, y0 = 1366 - j * 6, 482 + j * 44
        ln = np.c_[x0 - t * (440 - j * 24), y0 + 30 * np.sin(t * 2.2) + t ** 1.6 * 175]
        over(g, sheet(S, strip(ln, 5.5 * np.sin(math.pi * np.clip(t * .94 + .05, 0, 1)) ** .6 + .8), "#7FA0AE", WHALE2, 60 + j, tear=.6)
             * np.minimum(1, bl[..., 3:]), (2, 2, .25))
    r = np.random.default_rng(5)
    for j in range(46):                               # freckles
        a = r.random()
        px, py = 170 + a * 1060, 0
        top = np.interp(px, [170, 430, 680, 930, 1160, 1300], [385, 215, 140, 130, 185, 270])
        py = top + 26 + r.random() ** 1.7 * 190
        q = 2.4 + r.random() ** 3 * 8.5
        over(g, sheet(S, circle(px, min(py, 330 + r.random() * 25) if px > 960 else py, q), CREAM, "#9FC3CC", 400 + j, tear=.5, edge=.08), (2, 2, .3))
    over(g, sheet(S, circle(1128, 418, 38, 23), "#D9826F", "#E79C84", 21, tear=1.2), (2, 3, .22))
    fin = smooth([(960, 640), (900, 690), (760, 800), (600, 905), (540, 960), (700, 950), (880, 880), (1010, 760), (1030, 670)])
    over(g, sheet(S, fin, "#1D2B50", WHALE2, 14, rim=5, tear=2), (12, 12, .45))
    return pil(g)


def whale_eye(shut):
    S = (160, 160)
    g = np.zeros((160, 160, 4), np.float32)
    over(g, sheet(S, circle(80, 80, 37, 35), "#4A6C97", WHALE2, 31, tear=1, rim=2), None)
    if shut:
        t = np.linspace(-1, 1, 30)
        over(g, sheet(S, strip(np.c_[80 + t * 25, 88 + 9 * (1 - t * t)], 6 * (1 - t * t * .7)), "#0E1730", None, 32, tear=.4), (1, 1, .2))
    else:
        over(g, sheet(S, circle(82, 81, 26), CREAM, "#F1E3CB", 33, tear=.7), (2, 2, .35))
        over(g, sheet(S, circle(88, 83, 18.5), "#0E1730", "#1B2A4A", 34, tear=.5), (1, 1, .2))
        over(g, sheet(S, circle(82, 75, 6), "#FFFFFF", None, 35, tear=.3), None)
        lid = smooth([(42, 74), (58, 48), (82, 42), (108, 50), (120, 74), (100, 63), (80, 60), (60, 64)])
        over(g, sheet(S, lid, "#33507F", WHALE, 36, tear=.6), (3, 3, .4))
    return pil(g)


def fluke():
    S = (620, 760)
    tail = smooth([(310, 750), (272, 600), (284, 400), (268, 270), (170, 215), (60, 180), (25, 95), (120, 70), (235, 110), (310, 178),
                   (385, 110), (500, 70), (595, 95), (560, 180), (450, 215), (352, 270), (336, 400), (348, 600)])
    return pil(sheet(S, tail, WHALE, WHALE2, 15, rim=5, tear=2))


def whale(mode="open"):
    c = Cut(1500, 1000)
    c.glue(whale_body(), 0, 0, sh=None).glue(whale_eye(mode == "shut"), 1206 - 88, 352 - 88, 1.1)
    return c.done()


def snail(mode="open", long=False, hat=False, shades=False, scarf=False):
    """Facing right; the middle of the foot is at (230, 300)."""
    c = Cut(480, 340)
    k = 26 if long else 0
    BODY, B2 = "#E9C48C", "#F2D5A6"
    for dx, h in ((338 + k, 74), (392 + k, 84)):
        c.line([(372 + k + (dx - 372 - k) * t, 196 - (196 - h) * t) for t in np.linspace(0, 1, 16)], 13, BODY, tear=.5, rim=1.5)
    c.add(smooth([(60 - k, 300), (30 - k, 296), (90 - k, 274), (200, 258), (292, 246), (322 + k, 206), (344 + k, 164), (388 + k, 156), (424 + k, 186), (420 + k, 232), (386 + k, 276), (350 + k, 304), (200, 306)]), BODY, B2, rim=2.2)
    c.add(circle(196, 178, 112), "#D8604A", "#E57A62", rim=2.5, sh=(6, 8, .4))
    a = np.linspace(0, TAU * 2.35, 200)
    r = 98 * (1 - a / a[-1]) ** .9 + 5
    c.line(np.c_[196 + r * np.cos(a + .5), 180 + r * np.sin(a + .5)], np.linspace(15, 8, 200), "#F8CFA0", sh=(2, 3, .3))
    for dx, h in ((338 + k, 74), (392 + k, 84)):
        big = {"wow": 25}.get(mode, 21)
        c.add(circle(dx, h, big), CREAM, "#F1E3CB", sh=(2, 3, .3), tear=.5)
        if mode in ("shut", "smile"):
            u = np.linspace(-1, 1, 16)
            c.line(np.c_[dx + 13 * u, h + 2 - 7 * (1 - u * u)], 5, INK, sh=None)
        elif shades:
            c.add([(dx - 27, h - 13), (dx + 27, h - 13), (dx + 21, h + 14), (dx - 21, h + 14)], "#22263E", "#343A58", sh=(2, 3, .3))
        else:
            c.add(circle(dx + (0 if mode == "wow" else 5), h + (6 if mode == "sad" else 0), 8 if mode == "wow" else 11), INK, sh=None, tear=.2).add(circle(dx + 1, h - 5, 3.4), "#FFFFFF", sh=None, tear=.1)
            if mode == "sad":
                c.add([(dx - 25, h - 25), (dx + 25, h - 25), (dx + 25, h - 9 + (6 if dx > 360 + k else -4)), (dx - 25, h - 9 + (-4 if dx > 360 + k else 6))], BODY, sh=(1, 2, .3), tear=.4)
    if shades:
        c.line([(338 + k, 66), (392 + k, 74)], 5, "#22263E", sh=None)
    c.add(circle(398 + k, 214, 13, 9), "#E8876E", sh=None, tear=.5)
    u = np.linspace(-1, 1, 20)
    if mode == "sad":
        c.line(np.c_[404 + k + 11 * u, 240 - 6 * (1 - u * u)], 4.5, INK, sh=None)
    elif mode == "wow":
        c.add(circle(406 + k, 238, 7, 8), INK, sh=None, tear=.3)
    else:
        c.line(np.c_[402 + k + 14 * u, 232 + 8 * (1 - u * u)], 4.5, INK, sh=None)
    if scarf:
        c.line([(322 + k + 84 * t, 262 + 12 * math.sin(t * 3)) for t in np.linspace(0, 1, 16)], 24, "#2F7F86", tear=.6, rim=1.5).add([(330 + k, 262), (352 + k, 268), (340 + k, 326), (314 + k, 318)], "#459499", sh=(2, 3, .3), rim=1.5)
    if hat:
        c.glue(party_hat(0), 300 + k, 68, .62)
    return c.done()


def party_hat(i):
    """The brim's middle is at (100, 170)."""
    a, b, d = (("#2F7F86", "#459499", "#FFD36B"), ("#7A4B86", "#8E5F9A", "#F4A6B7"), ("#F0B13C", "#F6C25C", "#C8362F"))[i]
    c = Cut(200, 200)
    c.add([(100, 34), (150, 172), (50, 172)], a, b, rim=2)
    for y, w in ((86, 34), (126, 62)):
        c.line([(100 - w / 2, y + 8), (100 + w / 2, y - 8)], 10, d, sh=(1, 1, .2))
    c.add(circle(100, 34, 17), d, CREAM, tear=1.6, rim=1.5)
    return c.done()


def hanger(mode):
    """Mouse, leaning back with both hands round something at (268, 226)."""
    c = Cut(420, 340)
    c.glue(mouse(mode), 0, 0, sh=None)
    for (x0, y0), y1, d in (((172, 268), 250, 9), ((176, 254), 202, -9)):
        l = [(x0 + (262 - x0) * t, y0 + (y1 - y0) * t + d * math.sin(math.pi * t)) for t in np.linspace(0, 1, 24)]
        c.line(l, np.linspace(27, 21, 24), "#A79DB6", tear=.5, rim=1.8, sh=(4, 5, .35))
        c.add(circle(x0 + 1, y0, 13), "#A79DB6", "#BDB4CA", sh=None, tear=.4)
        c.add(smooth([(248, y1 - 14), (272, y1 - 18), (287, y1 - 5), (283, y1 + 12), (262, y1 + 16), (246, y1 + 9)]), "#EDA59B", "#F3B9AD", rim=1.6, sh=(3, 4, .4), tear=.6)
        for k in (-5, 4):
            c.line([(267, y1 + k), (283, y1 + k + 1)], 2.2, "#C97F76", sh=None)
    return c.done()


def face(c, x, y, k, mode, glasses=False):
    c.eyes([(x - 34 * k, y), (x + 34 * k, y)], 9 * k, "shut" if mode in ("shut", "smile", "blink") else "wow" if mode == "awake" else "open")
    for s in (-1, 1):
        c.add(circle(x + s * 54 * k, y + 28 * k, 15 * k, 10 * k), BLUSH, sh=None, tear=.5)
    u = np.linspace(-1, 1, 20)
    w = 24 if mode in ("happy", "smile") else 15
    if mode == "sad":
        c.line(np.c_[x + 14 * k * u, y + 44 * k - 7 * k * (1 - u * u)], 4.5 * k, INK, sh=None)
        for s in (-1, 1):
            c.line([(x + s * 46 * k, y - 22 * k), (x + s * 24 * k, y - 31 * k)], 4.5 * k, HAIR if not glasses else "#A9A3AE", sh=None)
    elif mode in ("awake", "blink"):                                            # has not slept since Tuesday
        c.line(np.c_[x + 17 * k * u, np.full(20, y + 44. * k)], 4.8 * k, INK, sh=None)
    else:
        c.line(np.c_[x + w * k * u, y + 38 * k + 11 * k * (1 - u * u)], 4.8 * k, INK, sh=None)
    c.add(circle(x, y + 16 * k, 7 * k, 5.5 * k), "#A9683F", sh=(1, 1, .2), tear=.4)


def mina(mode="happy", arms="open"):
    """Feet at (260, 620)."""
    c = Cut(520, 650)
    c.add(circle(260, 178, 100, 104), HAIR, "#3A2A33", rim=2)
    for s in (-1, 1):
        c.add(circle(260 + s * 92, 92, 43), HAIR, "#3A2A33", rim=2).add(circle(260 + s * 72, 116, 13), "#E2562B", sh=(1, 2, .3))
        c.line([(260 + s * 30, 500), (260 + s * 32, 606)], 27, SKIN, tear=.8, rim=1.5)
        c.add(circle(260 + s * 40, 612, 32, 15), "#C8362F", "#DB5140", rim=1.5)
        if arms == "open":
            c.line([(260 + s * (48 + 150 * t), 330 - 80 * t - 26 * math.sin(t * 3)) for t in np.linspace(0, 1, 20)], 34, DRESS, tear=.9, rim=2)
            c.add(circle(260 + s * 208, 240, 23), SKIN, SKIN2, rim=1.5)
    c.add(smooth([(260, 288), (314, 306), (350, 420), (372, 520), (260, 544), (148, 520), (170, 420), (206, 306)]), DRESS, "#F6C25C", rim=2)
    c.add(smooth([(260, 296), (298, 304), (284, 332), (260, 342), (236, 332), (222, 304)]), CREAM, "#F6E9D2", sh=(2, 3, .25))
    for y in (384, 428):
        c.add(circle(260, y, 7), "#C8362F", sh=(1, 2, .3), tear=.4)
    c.add(circle(260, 198, 82, 88), SKIN, SKIN2, rim=2)
    c.add(smooth([(176, 186), (182, 122), (222, 90), (262, 84), (302, 92), (340, 124), (344, 186), (322, 150), (286, 138), (258, 122), (232, 142), (198, 150)]), HAIR, "#3A2A33", rim=1.5, sh=(3, 4, .3))
    face(c, 260, 204, 1, mode)
    return c.done()


def grandma(mode="open"):
    """A bust, cut off at y 900; the chin is at y 402."""
    c = Cut(760, 900)
    c.add(circle(380, 92, 66), GREY, "#EDEAF0", rim=2.5).add(circle(380, 262, 156, 160), GREY, "#EDEAF0", rim=2.5)
    c.add(smooth([(380, 402), (520, 436), (628, 560), (680, 760), (690, 940), (70, 940), (80, 760), (132, 560), (240, 436)]), "#7A4B86", "#8E5F9A", rim=3)
    c.add(smooth([(380, 420), (470, 440), (450, 560), (380, 640), (310, 560), (290, 440)]), "#F2D8B4", "#F8E6CB", sh=(3, 4, .3))
    for s in (-1, 1):
        c.add(smooth([(380 + s * 60, 424), (380 + s * 170, 452), (380 + s * 268, 600), (380 + s * 300, 940), (380 + s * 130, 940), (380 + s * 40, 690)]), "#2F7F86", "#459499", rim=2.5)
        for k in range(5):
            c.line([(380 + s * (120 + 34 * k), 560 + 60 * k), (380 + s * (150 + 30 * k), 640 + 60 * k)], 5, "#BFE0DC", sh=None)
    c.add(circle(380, 278, 124, 130), SKIN, SKIN2, rim=2.5)
    for s in (-1, 1):
        c.add(smooth([(380, 146), (380 + s * 70, 156), (380 + s * 122, 214), (380 + s * 128, 268), (380 + s * 96, 224), (380 + s * 40, 192)]), GREY, "#EDEAF0", rim=1.5, sh=(3, 4, .3))
    face(c, 380, 280, 1.45, mode, True)
    for s in (-1, 1):
        a = np.linspace(0, TAU, 60)
        c.line(np.c_[380 + s * 50 + 39 * np.cos(a), 280 + 36 * np.sin(a)], 6, "#8A3B34", sh=(2, 3, .3))
        c.line([(380 + s * 88, 276), (380 + s * 122, 264)], 5, "#8A3B34", sh=None)
        for k in (0, 1):
            c.line([(380 + s * 96, 306 + 13 * k), (380 + s * 112, 302 + 15 * k)], 2.4, "#9A5F3C", sh=None)
    c.line([(369, 274), (380, 268), (391, 274)], 5, "#8A3B34", sh=None)
    return c.done()


def hand(at_, turn, k, side):
    """A mitten: the wrist is at at_, the fingers point along turn, the thumb is on side."""
    p = np.array([(-14, -20), (20, -25), (50, -21), (64, -4), (56, 14), (26, 21), (-14, 20)], float) * k
    th = np.array([(4, -14), (18, -40), (34, -44), (38, -30), (28, -12)], float) * k
    r = np.array([[math.cos(turn), -math.sin(turn)], [math.sin(turn), math.cos(turn)]])
    g = np.zeros((AH, AW, 4), np.float32)
    put = lambda q: smooth(q * (1, side)) @ r.T + at_
    over(g, sheet((AW, AH), put(th), SKIN, SKIN2, 1040, tear=.5, rim=2), None)
    over(g, sheet((AW, AH), put(p), SKIN, SKIN2, 1041, tear=.5, rim=2), (2, 3, .25))
    return g


def gran_arm(b, side):
    """Her sleeve and hand, from an elbow hidden below the sill."""
    l = bez(b) - (AX, AY)
    g = np.zeros((AH, AW, 4), np.float32)
    over(g, hand(l[-1], math.atan2(*(l[-1] - l[-8])[::-1]), 1.22, side), None)
    over(g, sheet((AW, AH), strip(l, np.linspace(112, 74, len(l))), "#7A4B86", "#8E5F9A", 1050, tear=.7, rim=2.5), (3, 4, .3))
    over(g, sheet((AW, AH), strip(l[-9:], 80), "#F2D8B4", "#F8E6CB", 1051, tear=.6, rim=2), (3, 4, .3))
    g[1500 - AY:] = 0                                                # nothing shows under the sill
    return pil(g)


CAST = dict(mouse=(mouse, (150, 300), 150, 1), hog=(hedgehog, (170, 250), 130, 1), hare=(hare, (190, 500), 250, 1), bear=(bear, (290, 540), 400, 1), fox=(fox, (170, 420), 264, 1), whale=(whale, (720, 975), 355, .42))  # cut by, feet, height, usual size


# ---------- scenery ----------
def full(w, h, c1, c2, seed, fade=None):
    return pil(sheet((w, h), [(0, 0), (w, 0), (w, h), (0, h)], c1, c2, seed, tear=0, fade=fade))


def drape(c1, c2, seed, w=1500, h=1700, amp=26):
    """A sheet whose lower edge is a torn wave: night coming down."""
    x = np.arange(-20, w + 21, 6.)
    y = h - 90 + amp * np.sin(x / 150 + seed) + amp * .6 * np.sin(x / 67 + seed * 2)
    return pil(sheet((w, h), np.r_[[(-20, -20), (w + 20, -20)], np.c_[x, y][::-1]], c1, c2, seed, rim=6, tear=2.2))


def swell(c1, c2, seed, w=1500, h=2580, amp=46, both=True):
    """A tall sheet with a wave along the top, and one along the bottom, that wipes the page."""
    x = np.arange(-20, w + 21, 6.)
    f = lambda k: amp * (1 - np.abs(np.sin(x / 210 + k)) ** 1.4) + amp * .4 * np.sin(x / 95 + k)
    low = h - 40 - f(seed + 2) if both else x * 0 + h + 20
    return pil(sheet((w, h), np.r_[np.c_[x, 110 - f(seed)], np.c_[x, low][::-1]], c1, c2, seed, rim=6, tear=2.2))


def star(seed, r=46):
    k = 5
    a = -np.pi / 2 + np.arange(2 * k) * np.pi / k
    q = np.where(np.arange(2 * k) % 2, r * .46, r)
    return pil(sheet((120, 120), np.c_[60 + np.cos(a) * q, 60 + np.sin(a) * q], "#FFE9B0", "#FBD583", seed, tear=.9, rim=1.6))


def crescent():
    """A new moon, asleep."""
    S = (420, 420)
    a = np.linspace(-2.2, 2.2, 90)
    outer = np.c_[230 - 150 * np.cos(a), 210 + 150 * np.sin(a)]
    b = np.linspace(2.2, -2.2, 90)
    q = np.linspace(-1, 1, 90)
    ends = outer[-1], outer[0]
    inner = np.c_[ends[0][0] - 118 * (1 - q ** 2), np.linspace(ends[0][1], ends[1][1], 90)]
    return pil(sheet(S, np.r_[outer, inner], "#FFF0C6", "#F8DC9C", 131, tear=1.6, rim=4))


def land(c1, c2, seed, amp, h=1100, w=2560, lam=420):
    x = np.arange(-20, w + 21, 8.)
    y = 150 - amp * np.sin(x / lam + seed) - amp * .35 * np.sin(x / (lam * .37) + seed * 3)
    return pil(sheet((w, h), np.r_[np.c_[x, y], [(w + 20, h + 20), (-20, h + 20)]], c1, c2, seed, tear=2, rim=5))


def grass(c1, c2, seed, w=2560, h=1100):
    r, pts, x = np.random.default_rng(seed), [(-20, h + 20)], -20.
    while x < w + 20:
        b, t = 13 + r.random() * 14, 34 + r.random() ** 2 * 74
        pts += [(x, 128), (x + b * .5 + r.normal() * 9, 128 - t), (x + b, 128)]
        x += b
    return pil(sheet((w, h), pts + [(w + 20, h + 20)], c1, c2, seed, tear=.8, rim=2))


def pine(seed, c1, c2):
    g = np.zeros((520, 300, 4), np.float32)
    over(g, sheet((300, 520), [(138, 420), (162, 420), (164, 515), (136, 515)], "#3A2C36", "#4A3A40", seed, tear=.8), None)
    for k, (y, w) in enumerate(((430, 130), (320, 104), (215, 76))):
        over(g, sheet((300, 520), [(150, y - 190), (150 + w, y), (150 + w * .45, y - 14), (150, y + 6), (150 - w * .45, y - 14), (150 - w, y)], c1, c2, seed + k + 1, tear=1.2, rim=2.5), (5, 7, .35))
    return pil(g)


def flake(seed, r):
    a = np.arange(12) * np.pi / 6
    q = np.where(np.arange(12) % 2, r * .45, r)
    return pil(sheet((70, 70), np.c_[35 + np.cos(a) * q, 35 + np.sin(a) * q] if seed % 2 else circle(35, 35, r * .8), "#FFFFFF", "#E9F0F6", seed, tear=.9, edge=.1))


def cloud(w, h, lumps, c1, c2, seed):
    r = np.random.default_rng(seed)
    x = np.linspace(40, w - 40, 600)
    top = np.full(600, h - 40.)
    for i in range(lumps):
        cx = 40 + (w - 80) * (.13 + .74 * (i + .5) / lumps) + r.normal() * 10
        rad = (w - 80) / lumps * (.62 + .32 * r.random()) * (1.15 - abs(i + .5 - lumps / 2) / lumps)
        rad = min(rad, cx - 42, w - 42 - cx)
        cy = h - 40 - rad * .3 - (h * .3) * math.sin(math.pi * (i + .5) / lumps) ** 1.5
        d = rad ** 2 - (x - cx) ** 2
        top = np.minimum(top, np.where(d > 0, cy - np.sqrt(np.maximum(d, 0)), 1e9))
    on = top < h - 41
    x, top = x[on], top[on]
    u = np.linspace(-1, 1, len(x))
    base = h - 62 + 34 * (1 - u ** 6) + 5 * np.sin(u * 5 + seed)
    return sheet((w, h), np.r_[np.c_[x, np.minimum(top, base)], np.c_[x, base][::-1]], c1, c2, seed, rim=4, tear=1.6)


def wave_row(i):
    """One strip of sea: a pale sheet peeping over a darker one, with foam cut and stuck on."""
    r = np.random.default_rng(40 + i)
    w, h = 2400, 760
    P = 118 + i * 34                                  # crests widen toward the viewer
    A = 13 + i * 6.2
    x = np.arange(-10, w + 11, 4.)

    def crest(ph, amp, stretch=1):
        u = (x + ph) / (P * stretch) + .22 * np.sin(x / 390 + i)
        cusp = 1 - np.abs(np.sin(math.pi * u)) ** 1.45
        roll = .5 + .5 * np.cos(TAU * u + .5)
        swell = .72 + .28 * np.sin(x / 510 + i * 2.1)
        return 110 - amp * swell * (.62 * cusp + .38 * roll)

    def under(y):
        return np.r_[np.c_[x, y], [(w + 10, h), (-10, h)]]

    c, lite = SEA[i], SEA[max(0, i - 2)]
    ph = r.random() * P
    g = np.zeros((h, w, 4), np.float32)
    over(g, sheet((w, h), under(crest(ph + P * .46, A * 1.25, 1.37) - 8), lite, SEA[max(0, i - 1)], 100 + i, rim=3 + i * .35, tear=1.5), None)
    y = crest(ph, A) + 9 + i * 1.5
    over(g, sheet((w, h), under(y), c, SEA[min(8, i + 1)], 200 + i, rim=3 + i * .35, tear=1.6,
                  fade=(SEA[min(8, i + 1)], 120, 420)), (5 + i * .6, 5 + i * .6, .34))
    k = 0
    while k < w:                                      # foam: tapering slivers that follow the crest
        L = P * (.5 + .9 * r.random())
        m = (x > k) & (x < k + L)
        if m.sum() > 12:
            t = (x[m] - k) / L
            line = np.c_[x[m], y[m] + 15 + i * 3.2 + r.random() * 5]
            th = np.sin(math.pi * t) ** .7 * (3.2 + i * .85) + .5
            over(g, sheet((w, h), strip(line, th), CREAM if r.random() < .6 else lite, lite, 300 + int(k) + i, tear=.5),
                 (2, 2, .3))
        k += L + P * (.35 + r.random() * 1.2)
    return pil(g)


def curl(seed, c1, c2, L=300, turns=1.25):
    """A strip of paper that rises and rolls over at the end."""
    S = (460, 460)
    t = np.linspace(0, 1, 70)
    stem = np.c_[60 + 34 * t ** 2, 430 - L * t]
    a = np.linspace(math.pi, math.pi + TAU * turns, 110)
    rad = np.linspace(74, 13, 110)
    c = stem[-1] + [74, 0]
    ln = np.r_[stem, np.c_[c[0] + rad * np.cos(a), c[1] + rad * np.sin(a)][1:]]
    return pil(sheet(S, strip(ln, np.linspace(30, 11, len(ln))), c1, c2, seed, tear=.8, rim=1.6))


def drop(seed, c):
    return pil(sheet((80, 100), smooth([(40, 10), (56, 42), (62, 64), (40, 88), (18, 64), (24, 42)]), c, CREAM, seed, tear=.8, rim=1.5))


def boat_back():
    S = (520, 420)
    g = np.zeros((420, 520, 4), np.float32)
    over(g, sheet(S, [(40, 205), (260, 262), (480, 205), (392, 300), (128, 300)], "#D9C7A8", "#C9B290", 51, tear=.7), None)
    return pil(g)


def boat_front():
    """A folded boat: two hull faces that meet at the fold, and a red band."""
    S = (520, 420)
    g = np.zeros((420, 520, 4), np.float32)
    over(g, sheet(S, [(36, 200), (262, 278), (484, 200), (392, 348), (132, 348)], "#FCF5E6", "#F0E2C8", 52, tear=.8, edge=.2), None)
    fold = sheet(S, [(262, 278), (484, 200), (392, 348), (262, 348)], "#E9D8BA", "#DEC9A6", 53, tear=.6)
    over(g, fold, (2, 3, .16))
    a = g[..., 3:].copy()
    over(g, sheet(S, [(30, 226), (262, 306), (490, 226), (470, 255), (262, 328), (50, 255)], SCARF, "#DB5140", 54, tear=.8) * a, (2, 3, .25))
    return pil(g)


def bird():
    S = (200, 120)
    g = np.zeros((120, 200, 4), np.float32)
    over(g, sheet(S, smooth([(100, 72), (70, 38), (18, 26), (62, 58), (92, 88)]), CREAM, "#EAD9BE", 95, tear=.7), None)
    over(g, sheet(S, smooth([(98, 74), (130, 36), (184, 30), (138, 60), (106, 88)]), CREAM, "#DCC6A5", 96, tear=.7), (3, 3, .3))
    return pil(g)


def pot(c1, c2, seed):
    S = (240, 300)
    g = np.zeros((300, 240, 4), np.float32)
    r = np.random.default_rng(seed)
    for k in range(9):
        a, d = -math.pi * (.12 + .76 * r.random()), 60 + 50 * r.random()
        x, y = 120 + d * math.cos(a), 170 + d * math.sin(a)
        over(g, sheet((240, 300), smooth([(120, 176), ((120 + x) / 2 + 14, (176 + y) / 2), (x, y), ((120 + x) / 2 - 14, (176 + y) / 2)]), "#4F9A62", "#6BB478", seed + k, tear=.6, rim=1), (2, 3, .3))
        over(g, sheet((240, 300), circle(x, y, 19), c1, c2, seed + 20 + k, tear=1.4, rim=1.5), (2, 3, .3))
    over(g, sheet((240, 300), [(62, 176), (178, 176), (162, 284), (78, 284)], "#C8653F", "#D97E58", seed + 40, tear=.8, rim=2), (3, 5, .35))
    over(g, sheet((240, 300), box(52, 164, 136, 30), "#D97E58", "#C8653F", seed + 41, tear=.8, rim=1.5), (2, 4, .35))
    return pil(g)
