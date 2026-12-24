"""The matchbox cast and their labels: a tiger with a rajah's moustache, an elephant, a train, a moon, a fish and a mango. No real brand's label or name.

A colour is (yellow, red, blue), each 0 to 1, or "K" for solid black. A figure draws itself on a Label with its feet or its middle at the origin: with L.at(x, y, turn, size): sit(L).
"""
import math
import numpy as np
from scipy.ndimage import gaussian_filter, shift as nshift
from .litho import LH, LW, Label, closed, ell, normals, opened, print_, ribbon

INKS = dict(y="#F8B81C", r="#DE3426", b="#1E8590", k="#1C181D", paper="#F2E4C4")
BLUE, SEA = (0, 0, 1), (0, 0, .45)
OR, WH, YE, RE, PK = (1, .46, 0), (0, 0, 0), (1, 0, 0), (1, 1, 0), (0, .5, 0)

def stripe(L, p, w=16):
    """A tapered tiger stripe from the outline inward."""
    L.line(p, [w * .9, w, w * .75, 1])

def head(L, look=(0, 0), mouth="lick", col=OR, eyes="open"):
    for s in (-1, 1):                                                                     # ears
        L.shape([(s * 74, -104), (s * 92, -164), (s * 138, -170), (s * 162, -126), (s * 138, -72)], col); L.shape([(s * 98, -108), (s * 110, -142), (s * 134, -144), (s * 142, -116), (s * 126, -86)], PK, 5)
    face = [(0, -150), (62, -142), (118, -106), (146, -48), (152, 4), (182, 40), (146, 50), (158, 88), (116, 88), (112, 122), (64, 128), (0, 142), (-64, 128), (-112, 122), (-116, 88), (-158, 88), (-146, 50), (-182, 40), (-152, 4), (-146, -48), (-118, -106), (-62, -142)]
    def marks():
        for s in (-1, 1):
            L.flat(closed([(s * 200, 34), (s * 128, 22), (s * 96, 62), (s * 70, 140), (s * 200, 140)]), WH)   # white ruff
            for p, w in (([(s * 172, -34), (s * 128, -26), (s * 100, -8)], 17), ([(s * 176, 2), (s * 142, 6), (s * 112, 22)], 15), ([(s * 172, 66), (s * 142, 56), (s * 118, 56)], 12), ([(s * 140, 104), (s * 116, 90), (s * 100, 84)], 11)): stripe(L, p, w)
            stripe(L, [(s * 34, -152), (s * 30, -122), (s * 16, -98)], 14); stripe(L, [(s * 74, -142), (s * 62, -118), (s * 44, -102)], 13)
        L.line([(0, -156), (0, -120), (0, -84)], [15, 17, 2])
    L.shape(face, col, 9, inside=marks)
    for s in (-1, 1):                                                                     # brow patches, eyes
        L.flat(closed([(s * 22, -58), (s * 44, -92), (s * 84, -88), (s * 100, -52), (s * 60, -42)]), WH)
        if eyes == "happy": L.line([(s * 56 - 36, -22), (s * 56 - 22, -48), (s * 56, -58), (s * 56 + 22, -48), (s * 56 + 36, -22)], [5, 12, 14, 12, 5])
        elif eyes == "tight": [L.line([(s * 20 + s * 6, -34), (s * 56, -34 + d * 9), (s * 92, -34 + d * 24)], [12, 11, 6]) for d in (-1, 1)]
        else:
            e = ell(s * 56, -34, 39, 43); p = (13, 14) if eyes == "shock" else (21, 23); x, y = s * 56 + look[0] * 17, -34 + look[1] * 18
            def ball(s=s, x=x, y=y, p=p):
                L.flat(ell(x, y, *p), "K"); L.flat(ell(x - 7, y - 9, 7 if eyes != "shock" else 4), WH)
                if eyes == "half": L.flat([(s * 56 - 50, -90), (s * 56 + 50, -90), (s * 56 + 50, -40), (s * 56 - 50, -40)], col); L.line([(s * 56 - 50, -40), (s * 56, -40), (s * 56 + 50, -40)], [9, 9, 9])
            L.shape(e, WH, 9, inside=ball); L.outline(e, 9)
        up = 14 if eyes == "shock" else 0
        if eyes != "half": L.line([(s * 14, -64 - up * 1.6), (s * 46, -86 - up), (s * 100, -66 - up)], [5, 15, 3])
    L.shape([(0, 0), (46, 14), (82, 50), (70, 92), (30, 104), (0, 98), (-30, 104), (-70, 92), (-82, 50), (-46, 14)], WH, 0)
    L.flat(closed([(-16, -26), (16, -26), (24, 10), (0, 16), (-24, 10)]), col)
    if mouth == "lick":
        L.shape([(-52, 74), (0, 84), (58, 68), (46, 108), (6, 122), (-36, 110)], RE, 7); L.shape([(12, 92), (40, 78), (76, 78), (102, 56), (114, 72), (96, 104), (54, 118), (18, 114)], PK, 7); L.line([(40, 98), (68, 96), (92, 80)], [2, 6, 2])
    elif mouth == "wide":
        L.shape([(-54, 72), (0, 82), (54, 72), (48, 126), (0, 150), (-48, 126)], RE, 8); L.shape([(-28, 124), (0, 112), (28, 124), (18, 142), (-18, 142)], PK, 5); [L.shape([(s * 36, 76), (s * 20, 78), (s * 27, 98)], WH, 5, False) for s in (-1, 1)]
    elif mouth == "puff":                                                                 # holding his breath
        for t in (-1, 1): L.shape(ell(t * 88, 72, 50, 42), (0, .5, 0), 8)
        L.shape(ell(0, 88, 15, 12), RE, 7)
    elif mouth == "smile": L.shape([(-50, 72), (0, 84), (50, 72), (34, 108), (0, 118), (-34, 108)], RE, 8); L.flat(ell(0, 106, 18, 8), PK)
    elif mouth == "chew": L.line([(-40, 92), (-20, 84), (4, 94), (24, 84), (44, 94)], [4, 9, 9, 9, 4]); [L.shape(ell(x, y, 5), WH, 3) for x, y in ((62, 104), (80, 120))]
    elif mouth == "shut": L.line([(-44, 78), (-22, 92), (0, 76), (22, 92), (44, 78)], [3, 7, 7, 7, 3])
    L.shape([(-28, 8), (0, 2), (28, 8), (20, 30), (0, 42), (-20, 30)], RE, 7); L.line([(0, 40), (0, 60)], 6)
    for s in (-1, 1):                                                                     # the moustache
        m = [(s * 3, 54), (s * 34, 42), (s * 74, 58), (s * 112, 50), (s * 128, 18), (s * 110, 0), (s * 97, 14), (s * 107, 24)]
        L.line(m, [16, 30, 30, 22, 16, 13, 11, 8])

def paw(L, x, y, s=1, col=OR, k=1.):
    L.shape([(x - 44 * k, y + 6), (x - 34 * k, y - 26), (x, y - 36), (x + 34 * k, y - 26), (x + 46 * k, y + 6), (x + 32 * k, y + 22), (x - 32 * k, y + 22)], WH, 8)
    for d in (-13, 13): L.line([(x + d * k, y - 6), (x + d * k, y + 18)], [3, 7])

def tail(L, p, col=OR, w=(38, 38, 36, 34, 32, 26)):
    o = opened(p); q = ribbon(o, w); L.shape(q, col, 9, False)
    n = normals(o, False); m = len(o); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(w)), w) / 2
    for f in (.2, .36, .52, .68):
        i = int(f * m); j = min(m - 1, i + max(2, int(.055 * m))); L.flat(np.vstack([o[i:j] + n[i:j] * r[i:j, None], (o[i:j] - n[i:j] * r[i:j, None])[::-1]]), "K")
    i = int(.84 * m); L.flat(np.vstack([o[i:] + n[i:] * r[i:, None], (o[i:] - n[i:] * r[i:, None])[::-1]]), "K"); L.flat(ell(*o[-1], w[-1] / 2 + 1), "K")

def sit(L, look=(1, 0), mouth="lick", tilt=6, eyes="open", wag=0.):
    """Sitting up for his portrait, feet at y = 0, about 560 high."""
    tail(L, [(96, -40), (190, -30), (236 + 6 * wag, -96), (206 + 22 * wag, -168), (222 + 44 * wag, -240), (276 + 60 * wag, -262 + 20 * wag)])
    def back():
        for s in (-1, 1):
            for y, d in ((-262, 0), (-214, 10), (-166, 20)): stripe(L, [(s * (134 + d), y - 8), (s * (100 + d), y + 6), (s * (72 + d * .5), y + 2)], 20)
    L.shape([(0, -330), (74, -312), (116, -240), (140, -140), (150, -50), (120, 4), (0, 10), (-120, 4), (-150, -50), (-140, -140), (-116, -240), (-74, -312)], OR, 9, inside=back)
    for s in (-1, 1):                                                                     # haunches and hind feet
        def h():
            for y in (-120, -82, -46): stripe(L, [(s * 176, y - 8), (s * 146, y + 2), (s * 116, y)], 17)
        L.shape([(s * 84, -132), (s * 142, -138), (s * 172, -84), (s * 164, -20), (s * 120, 8), (s * 76, -6)], OR, 9, inside=h); paw(L, s * 138, 2)
    L.shape([(0, -318), (62, -296), (72, -220), (52, -120), (34, -40), (0, -26), (-34, -40), (-52, -120), (-72, -220), (-62, -296)], WH, 0)
    for s in (-1, 1):                                                                     # front legs
        def g():
            for y in (-186, -142, -98): stripe(L, [(s * 98, y - 6), (s * 74, y + 4), (s * 52, y)], 16)
        L.shape([(s * 44, -232), (s * 84, -226), (s * 90, -130), (s * 82, -14), (s * 28, -14), (s * 22, -120)], OR, 9, inside=g); paw(L, s * 54, 4)
    with L.at(0, -404, tilt): head(L, look, mouth, eyes=eyes)

def haunch(L, x, y, r): L.line([(x - r * .2, y - r), (x + r * .62, y - r * .72), (x + r, y), (x + r * .72, y + r * .66)], [2, 8, 9, 3])
def leap(L, look=(1, -.2), mouth="wide", eyes="open", nod=-6, hind=0., fore=0., wag=0.):
    """Side-on, stretched right out, going right. Centred on the belly, about 900 long."""
    tail(L, [(-262, -26), (-340, -52 + 14 * wag), (-400, -10 + 30 * wag), (-452, -40 + 34 * wag), (-452 - 16 * wag, -104 + 26 * wag), (-414 - 26 * wag, -120 + 14 * wag)])
    def leg(p, w, st, far=False):
        o = opened(p); L.shape(ribbon(o, w), OR, 9, False, inside=lambda: [L.line([o[int(f * (len(o) - 1))] + (dx, dy), o[int(f * (len(o) - 1))]], [15, 2]) for f, dx, dy in st])
        L.flat(ell(*o[0], w[0] / 2 - 3), OR)                                                # no seam where the leg meets the body
        e = o[-1]; a = math.degrees(math.atan2(*(o[-1] - o[-6])[::-1]))
        with L.at(*e, a - 90, .92): paw(L, 0, 8)
    leg([(-206, 10), (-286, 44 - 34 * hind), (-372 + 14 * abs(hind), 30 - 84 * hind)], [92, 62, 46], ()); leg([(196, 0), (330, 24 + 26 * fore), (452 - 14 * abs(fore), -34 + 84 * fore)], [84, 60, 48], ((.72, 0, -34), (.84, 0, -32)))
    def st():
        for x, w in ((-196, 22), (-132, 24), (-66, 24), (0, 24), (66, 24), (130, 22)): L.line([(x - 6, -118), (x + 8, -66), (x + 2, -14)], [w, w, w * .7, 1])
        L.flat(closed([(-190, 118), (-150, 58), (0, 46), (150, 60), (210, 130), (0, 140)]), WH)
    L.shape([(-270, -30), (-226, -84), (-130, -86), (0, -72), (130, -92), (216, -84), (246, -20), (214, 60), (110, 84), (0, 72), (-120, 78), (-216, 84), (-272, 34)], OR, 9, inside=st)
    leg([(-206, 34), (-262, 96 + 24 * hind), (-350 + 12 * abs(hind), 118 + 66 * hind)], [112, 70, 48], ((.28, -30, -44), (.5, -20, -40), (.72, -14, -34)))
    leg([(180, 28), (300, 92 - 22 * fore), (440 - 12 * abs(fore), 74 - 76 * fore)], [100, 66, 50], ((.5, 14, -46), (.66, 6, -42), (.82, 0, -36)))
    haunch(L, -200, 34, 58)
    with L.at(232, -112, nod, .96): head(L, look, mouth, eyes=eyes)
def limb(L, p, w, n=3, side=1, k=1.):
    """An arm or leg along p, ending in a paw that follows its direction."""
    o = opened(p); r = ribbon(o, w); m = len(o); N = normals(o, False); W_ = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(w)), w) / 2
    L.shape(r, OR, 9, False, inside=lambda: [L.line([o[i] + N[i] * W_[i] * side * 1.1, o[i] + N[i] * W_[i] * side * .3, o[i] - N[i] * W_[i] * side * .25], [15, 12, 1]) for i in (int(f * m) for f in np.linspace(.3, .78, n))])
    L.flat(ell(*o[0], w[0] / 2 - 3), OR); d = o[-1] - o[-6]
    with L.at(*o[-1], math.degrees(math.atan2(d[1], d[0])) - 90, .86 * k): paw(L, 0, 8)
def pose(L, arms, legs, look=(0, 0), mouth="shut", eyes="open", tilt=0, face=(0, -404), tl=None, front=(1, 1)):
    """Standing, feet at y = 0, any arms and legs. front: which arms pass before the face."""
    tail(L, tl or [(70, -120), (170, -90), (226, -150), (200, -220), (226, -286), (280, -300)])
    for i, p in enumerate(arms):
        if not front[i]: limb(L, p, [66, 58, 46], side=1 if i else -1)
    for i, p in enumerate(legs): limb(L, p, [92, 72, 54], 2, 1 if i == 0 else -1)
    def back():
        for s in (-1, 1):
            for y in (-268, -224, -180, -136): stripe(L, [(s * 146, y - 8), (s * 108, y + 6), (s * 76, y + 2)], 18)
    L.shape([(0, -336), (72, -318), (108, -250), (126, -160), (106, -92), (0, -72), (-106, -92), (-126, -160), (-108, -250), (-72, -318)], OR, 9, inside=back); L.shape([(0, -320), (54, -290), (70, -200), (56, -114), (0, -92), (-56, -114), (-70, -200), (-54, -290)], WH, 0)
    with L.at(*face, tilt): head(L, look, mouth, eyes=eyes)
    for i, p in enumerate(arms):
        if front[i]: limb(L, p, [66, 58, 46], side=1 if i else -1)


# ---------- hands and arms that hold something ----------
def hand(L, x, y, rot, s=1., thumb=1):
    """A mitten with three fingers and a thumb, fingers pointing down before rot."""
    with L.at(x, y, rot, s):
        L.shape(ell(thumb * 33, 4, 13, 21, -thumb * 38), WH, 8)
        for u, v, a in ((-23, 34, 12), (23, 34, -12), (0, 42, 0)): L.shape(ell(u, v, 14.5, 22, a), WH, 8)
        p = ell(0, 4, 35, 31); L.outline(p, 8); L.flat(ell(0, 5, 33, 28), WH); [L.flat(ell(u, 24, 10, 13), WH) for u in (-21, 0, 21)]; L.flat(ell(thumb * 27, 6, 9, 11), WH)
def arm(L, p, w, st=3, side=-1):
    """A sleeve of fur with no paw; the shoulder melts into the body."""
    o = opened(p); N = normals(o, False); m = len(o); W_ = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(w)), w) / 2
    L.shape(ribbon(o, w), OR, 9, False, inside=lambda: [L.line([o[i] + N[i] * W_[i] * side * 1.1, o[i] + N[i] * W_[i] * side * .3, o[i] - N[i] * W_[i] * side * .25], [15, 12, 1]) for i in (int(f * m) for f in np.linspace(.34, .8, st))]); L.flat(ell(*o[0], w[0] / 2 + 2), OR)


# ---------- the labels ----------
GR, BL, TI = (1, 0, 1), (0, 0, 1), (0, 0, .4)
SETS = dict(bagh=INKS,
    hathi=dict(y="#F6C945", r="#E4572E", b="#4A6FA5", k="#1D1B26", paper="#F2E6CB"), rail=dict(y="#F3BE3C", r="#C93A2B", b="#3F7D5B", k="#1B1A17", paper="#EFE0BC"),
    chand=dict(y="#F9DB7A", r="#E8708A", b="#27407F", k="#141428", paper="#F1E8D2"), machhli=dict(y="#F5C22F", r="#F0644B", b="#1F9AA8", k="#17212B", paper="#F1E6CC"), aam=dict(y="#FBBE1E", r="#E63E46", b="#2E9E5B", k="#1D1A17", paper="#F6E8C6"))
X0, X1, Y0, Y1 = 66, 634, 208, 862

def rays(L, cx, cy, a, b, n=22, box=(X0, Y0, X1, Y1)):
    x0, y0, x1, y1 = box; L.rect(x0, y0, x1 - x0, y1 - y0, a)
    for q in (L.c, L.k): q.save(); L._path(q, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); q.clip()
    for i in range(n):
        t, d = 2 * math.pi * i / n, math.pi / n / 2; L.flat([(cx, cy), (cx + 1600 * math.cos(t - d), cy + 1600 * math.sin(t - d)), (cx + 1600 * math.cos(t + d), cy + 1600 * math.sin(t + d))], b)
    for q in (L.c, L.k): q.restore()
def clipbox(L, f, box=(X0, Y0, X1, Y1)):
    x0, y0, x1, y1 = box
    for q in (L.c, L.k): q.save(); L._path(q, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); q.clip()
    f()
    for q in (L.c, L.k): q.restore()
def border(L, band, bead, title, tcol, bg, foot):
    """Beaded band all round, the name on top, the trade line below. Leaves the picture window alone."""
    for r in ((0, 0, LW, 66), (0, LH - 66, LW, 66), (0, 0, 66, LH), (LW - 66, 0, 66, LH)): L.rect(*r, WH)
    for r in ((22, 22, LW - 44, 38), (22, LH - 60, LW - 44, 38), (22, 22, 38, LH - 44), (LW - 60, 22, 38, LH - 44)): L.rect(*r, band)
    nx, ny = 17, 25
    for i in range(nx + 1):
        for y in (41, LH - 41): L.flat(ell(41 + i * (LW - 82) / nx, y, 8.5, n=20), bead)
    for i in range(1, ny):
        for x in (41, LW - 41): L.flat(ell(x, 41 + i * (LH - 82) / ny, 8.5, n=20), bead)
    L.rect(66, 66, LW - 132, 142, bg); L.rect(66, 862, LW - 132, 72, bg)
    for a in ([(22, 22), (LW - 22, 22), (LW - 22, LH - 22), (22, LH - 22)], [(63, 63), (LW - 63, 63), (LW - 63, LH - 63), (63, LH - 63)]): L.outline(np.array(a, float), 6)
    for y in (208, 862): L.line([(63, y), (350, y), (LW - 63, y)], [7, 7, 7])
    L.word(title, 350, 138, 112, tcol, edge=5)
    L.word("SAFETY MATCHES", 350, 898, 38, foot, font="slab", spread=5)
    for x in (92, 608): star(L, x, 898, 13, foot)
def star(L, x, y, r, col, n=5, k=.42, w=0): L.shape([(x + r * (k if i % 2 else 1) * math.sin(i * math.pi / n), y - r * (k if i % 2 else 1) * math.cos(i * math.pi / n)) for i in range(2 * n)], col, w, False)

def bagh(L, gone=False, look=(1, 0), mouth="lick", sq=0., **k):
    border(L, RE, YE, "बाघ छाप", YE, RE, YE); rays(L, 350, 520, WH, YE)
    clipbox(L, lambda: L.shape([(40, 800), (200, 762), (350, 752), (500, 762), (660, 800), (660, 900), (40, 900)], GR, 8)); L.line([(63, 862), (350, 862), (637, 862)], [7, 7, 7])
    for x in (96, 128, 566, 598): [L.line([(x, 850), (x + d * .5, 815), (x + d, 786)], [9, 7, 1]) for d in (-16, 2, 18)]
    for m in (("edge", True) if gone else (False,)):
        L.hole = m
        with L.at(318, 836, 0, 1.08 * (1 - sq), (1 + sq) / (1 - sq)): sit(L, look, mouth, **k)
    L.hole = False

def elephant(L, look=(-.6, -.4), trunk=None, eyes="open", tache=False, legs=True):
    G, PI = (0, 0, .5), (0, .45, 0)
    L.shape([(150, 900), (150, 730), (240, 660), (460, 660), (550, 730), (550, 900)], G, 9); L.shape([(222, 900), (232, 760), (350, 720), (468, 760), (478, 900)], RE, 8); [L.flat(ell(x, y, 9), YE) for x, y in ((262, 806), (438, 806), (270, 846), (430, 846))]
    for s in (-1, 1): L.shape([(350 + s * 92, 452), (350 + s * 190, 380), (350 + s * 268, 440), (350 + s * 262, 580), (350 + s * 190, 668), (350 + s * 106, 610)], G, 9); L.shape([(350 + s * 124, 482), (350 + s * 188, 432), (350 + s * 232, 474), (350 + s * 226, 566), (350 + s * 182, 620), (350 + s * 130, 578)], PI, 6)
    for s in (-1, 1): L.shape([(350 + s * 58, 648), (350 + s * 98, 652), (350 + s * 112, 720), (350 + s * 150, 744), (350 + s * 100, 764), (350 + s * 62, 720)], WH, 7)
    L.shape([(350, 372), (430, 392), (472, 470), (462, 580), (412, 660), (350, 684), (288, 660), (238, 580), (228, 470), (270, 392)], G, 9)
    L.shape([(350, 378), (400, 396), (404, 440), (350, 520), (296, 440), (300, 396)], RE, 7); L.shape([(350, 404), (374, 424), (350, 474), (326, 424)], YE, 5); [L.flat(ell(350 + d, 392 + abs(d) * .1, 5), YE) for d in (-34, 34)]
    for s in (-1, 1):
        x = 350 + s * 68; k = 1.25 if eyes == "shock" else 1; q = .7 if eyes == "shock" else 1
        L.shape(ell(x, 552, 28 * k, 30 * k), WH, 7); L.flat(ell(x + look[0] * 17, 552 + look[1] * 30, 14 * q, 15 * q), "K"); L.flat(ell(x + look[0] * 17 - 4, 545 + look[1] * 30, 4.5), WH)
        if eyes == "half": L.flat([(x - 34, 515), (x + 34, 515), (x + 34, 546), (x - 34, 546)], G); L.line([(x - 32, 546), (x, 546), (x + 32, 546)], [8, 8, 8])
        else: u = 22 if eyes == "shock" else 0; L.line([(350 + s * 32, 508 - u), (350 + s * 64, 494 - u), (350 + s * 106, 514 - u)], [4, 12, 3])
    t = trunk or [(350, 604), (352, 690), (330, 770), (258, 800), (206, 762), (214, 706)]; o = opened(t); d = o[-1] - o[-5]; a = math.degrees(math.atan2(d[1], d[0])) + 90; e = o[-1]
    L.shape(ell(*e, 26, 15, a), PI, 8); L.band(t, [100, 86, 70, 58, 50, 46], G, 9); L.shape(ell(*e, 25, 14, a), PI, 7)
    with L.at(*e, a): [L.flat(ell(q, 0, 4.5, 6), "K") for q in (-9, 9)]
    L.flat(ell(350, 606, 44, 30), G)
    for f in (.3, .4, .5, .6, .7, .8): i = int(f * len(o)); n = normals(o, False)[i]; L.line([o[i] - n * 20, o[i] + (o[i + 1] - o[i]) * 1.2, o[i] + n * 20], [2, 5, 2])
    if tache:
        for s in (-1, 1): L.line([(350 + s * 3, 640), (350 + s * 40, 624), (350 + s * 92, 644), (350 + s * 136, 632), (350 + s * 154, 594), (350 + s * 132, 574), (350 + s * 118, 592), (350 + s * 130, 604)], [18, 34, 34, 25, 18, 14, 12, 8])
def hathi(L, gone=False, body=None, **k):
    border(L, BL, WH, "हाथी छाप", WH, BL, YE); rays(L, 350, 560, WH, (1, 0, 0))
    def f():
        for m in (("edge", True) if gone else (False,)): L.hole = m; elephant(L, **k)
        L.hole = False
    clipbox(L, body and (lambda: body(L)) or f)

def rail(L, xf=(0, 0, 0, 1), eyes=None):
    border(L, BL, YE, "रेल छाप", YE, BL, YE); rays(L, 350, 470, WH, (.95, 0, 0) if False else (0, 0, .35), 18)
    def g():
        L.shape([(40, 830), (660, 830), (660, 900), (40, 900)], YE, 8, False)
        with L.at(*xf): engine(L, eyes)
    clipbox(L, g)
def engine(L, eyes=None):
    if 1:
        for x, y, r in ((420, 330, 62), (500, 292, 72), (585, 262, 82), (455, 268, 58), (350, 352, 40)): L.shape(ell(x, y, r), WH, 8)
        for x, y, r in ((430, 322, 54), (500, 296, 64), (455, 280, 48), (580, 268, 72)): L.flat(ell(x, y, r), WH)
        [L.shape([(350 + d * 40 - 26, 836), (350 + d * 40 + 26, 836), (350 + d * 62 + 34, 880), (350 + d * 62 - 34, 880)], (1, .5, .5), 6, False) for d in (-5, -3, -1, 1, 3, 5)]
        L.shape([(316, 420), (322, 366), (300, 340), (400, 340), (378, 366), (384, 420)], "K", 0, False); L.shape([(170, 520), (170, 470), (530, 470), (530, 520)], RE, 9, False)
        L.shape([(196, 520), (504, 520), (504, 760), (196, 760)], BL, 9, False); L.shape(ell(350, 576, 158), BL, 10); L.shape(ell(350, 576, 132), YE, 8); L.shape(ell(350, 576, 112), BL, 8); star(L, 350, 612 if eyes is None else 634, 52 if eyes is None else 34, RE, 8, .5, 6)
        L.shape(ell(350, 500, 50), YE, 9); L.shape(ell(350, 500, 32), WH, 6)
        if eyes is not None:                                                              # the engine has noticed
            for s in (-1, 1): L.shape(ell(350 + s * 52, 584, 31, 33), WH, 8); L.flat(ell(350 + s * 52 + eyes[0] * 13, 584 + eyes[1] * 15, 13, 14), "K"); L.line([(350 + s * 12, 566), (350 + s * 48, 548), (350 + s * 98, 526)], [15, 17, 5])
        L.shape([(150, 716), (550, 716), (550, 770), (150, 770)], RE, 9, False)
        for s in (-1, 1): L.shape(ell(350 + s * 150, 743, 30), YE, 8); L.flat(ell(350 + s * 150, 743, 11), "K")
        L.shape([(210, 772), (490, 772), (566, 852), (134, 852)], RE, 9, False); [L.line([(350 + d * 26, 776), (350 + d * 34, 814), (350 + d * 41, 850)], [8, 8, 8], YE) for d in (-4, -3, -2, -1, 0, 1, 2, 3, 4)]

def chand(L, awake=True):
    border(L, RE, YE, "चाँद छाप", YE, BL, YE); L.rect(X0, Y0, 568, 654, BL)
    def g():
        r = np.random.default_rng(6)
        for x, y, s in ((120, 262, 17), (250, 250, 10), (580, 262, 18), (590, 640, 13), (110, 560, 11), (160, 380, 9), (600, 420, 10), (420, 244, 9), (108, 700, 12)): star(L, x, y, s, YE, 4 if s > 12 else 5, .35)
        a = np.linspace(-2.05, 2.05, 60); C = np.array([392, 440]); R = 176; p = [C + (R * math.sin(math.pi / 2 - t), -R * math.cos(math.pi / 2 - t)) for t in a]; q = [C + (-70 + 138 * math.cos(t), 138 * math.sin(t)) for t in np.linspace(2.1, -2.1, 60)]
        L.shape(ell(400, 440, 178), YE, 9); L.shape(ell(322, 418, 146), BL, 9); L.flat(ell(300, 414, 150), BL)
        if not awake: L.line([(478, 404), (504, 420), (532, 402)], [4, 11, 4]); L.shape(ell(484, 496, 12, 14), RE, 6)
        else: L.shape(ell(504, 408, 25, 27), WH, 7); L.flat(ell(494, 414, 12, 13), "K"); L.flat(ell(490, 410, 4), WH); L.line([(470, 378), (496, 362), (540, 386)], [4, 13, 4]); L.line([(462, 498), (484, 484), (512, 500)], [3, 9, 3]); L.shape([(470, 428), (444, 452), (470, 466)], YE, 7); L.flat(ell(532, 462, 20, 15), (1, .5, 0))
        for k, (y, c) in enumerate(((742, (0, .5, 1)), (782, BL), (824, (0, .5, 1)))): L.shape([(40, 900)] + [(40 + i * 31, y + (13 if i % 2 else -13) * (1 if k % 2 else -1)) for i in range(21)] + [(660, 900)], c, 7); [L.line([(470 + d - 26, y + 24), (470 + d, y + 18), (470 + d + 26, y + 24)], [2, 7, 2], YE) for d in ((-40, 30) if k != 1 else (0, 70))]
    clipbox(L, g)

def machhli(L, xf=(0, 0, 0, 1), look=(10, 20)):
    border(L, RE, WH, "मछली छाप", WH, RE, YE); L.rect(X0, Y0, 568, 654, (0, 0, .45))
    def g():
        for y in range(240, 880, 70): L.line([(40 + i * 40, y + (9 if i % 2 else -9)) for i in range(17)], 6, WH)
        for s, x in ((-1, 118), (1, 588)): [L.band([(x + d, 880), (x + d - 14, 800), (x + d + 12, 730), (x + d - 4, 670 + abs(d))], [22, 20, 16, 4], (1, 0, 1), 6) for d in (-26, 14)]
        with L.at(*xf): fish(L, look)
    clipbox(L, g)
def fish(L, look):
    if 1:
        L.shape([(470, 540), (560, 440), (612, 430), (590, 540), (614, 650), (556, 640)], RE, 9); L.shape([(270, 420), (350, 338), (450, 380), (440, 440)], RE, 9); L.shape([(300, 660), (350, 742), (420, 720), (410, 650)], RE, 9)
        def sc():
            for i in range(9):
                for j in range(8): x, y = 292 + i * 34, 392 + j * 40 + (i % 2) * 20; L.outline(ell(x, y, 25), 5)
            L.shape([(80, 380), (262, 380), (290, 540), (262, 700), (80, 700)], (1, .46, 0), 8)
        L.shape([(104, 556), (150, 450), (270, 396), (400, 420), (504, 540), (400, 656), (270, 682), (150, 640)], YE, 10, inside=sc)
        L.shape(ell(206, 500, 42, 44), WH, 9); L.flat(ell(206 + look[0], 500 + look[1], 20, 21), "K"); L.flat(ell(199 + look[0], 492 + look[1], 6), WH); L.line([(150, 440), (200, 432), (256, 468)], [5, 16, 5]); L.shape([(98, 588), (120, 566), (156, 576), (166, 594), (146, 618), (112, 616)], RE, 8); L.line([(108, 594), (134, 590), (160, 596)], [2, 6, 2])
        L.shape([(300, 548), (366, 520), (384, 566), (350, 606), (304, 590)], RE, 8); [L.shape(ell(x, y, q), WH, 6) for x, y, q in ((100, 500, 15), (124, 440, 21), (98, 360, 13), (150, 330, 25))]

def mango(L, bite=0, dot=True):
    """About 420 wide, centred."""
    def sh():
        L.flat(closed([(-300, 260), (-300, 60), (-190, -140), (-60, -210), (-104, -90), (-120, 40), (-60, 150), (40, 230)]), (1, .46, 0)); L.flat(closed([(-300, 260), (-290, 80), (-186, -90), (-164, 20), (-146, 110), (-100, 190), (-60, 240)]), (1, .74, 0))
    L.band([(18, -176), (8, -226), (34, -262)], [26, 20, 22], (1, .5, .5), 7); L.shape([(22, -214), (92, -286), (206, -282), (252, -232), (170, -192), (84, -186)], GR, 9); L.line([(34, -212), (120, -236), (232, -236)], [6, 6, 1])
    body = L.shape([(4, -188), (116, -180), (198, -96), (206, 24), (150, 130), (44, 196), (-80, 216), (-190, 204), (-246, 158), (-234, 128), (-196, 122), (-176, 66), (-170, -40), (-128, -136), (-66, -180)], YE, 11, inside=sh)
    L.shape([(74, -132), (128, -98), (154, -32), (132, -24), (98, -76), (60, -108)], WH, 0)
    if dot: L.flat(ell(148, 12, 11, 17), WH)
    if bite:                                                                              # three toothy scallops, and only card inside
        for q in (L.c, L.k): q.save(); L._path(q, body); q.clip()
        T = ((-168, -44, 50), (-108, -104, 56), (-34, -128, 48)) + (((-128, 0, 52), (-40, -46, 62), (34, -112, 46)) if bite > 1 else ()); [L.flat(ell(x, y, r + 10), "K") for x, y, r in T]; [L.flat(ell(x, y, r), WH) for x, y, r in T]; [L.flat(ell(x - 9, y - 9, r - 9), (0, 0, .35)) for x, y, r in T]; [L.flat(ell(x - 17, y - 17, r - 10), WH) for x, y, r in T]
        for q in (L.c, L.k): q.restore()
def aam(L, art=None, bite=False):
    border(L, BL, YE, "आम छाप", YE, RE, WH); rays(L, 350, 548, (0, .5, 0), WH, 20)
    if art: art(L)
    else:
        with L.at(346, 556, -6, 1.06): mango(L, bite)
    for x, y, s in () if art else ((124, 300, 24), (584, 790, 26), (112, 792, 17), (590, 330, 15)): star(L, x, y, s, YE, 4, .3, 5)
ALL = dict(bagh=bagh, hathi=hathi, rail=rail, chand=chand, machhli=machhli, aam=aam)


# ---------- printing them ----------
def put(f, x, y, rot=0, s=1, sx=1):
    def g(L):
        with L.at(x, y, rot, s, sx): f(L)
    return g
def burst(L, x, y, r, col, n=11, k=.68, rot=0): L.shape([(x + r * (1 if i % 2 else k) * math.cos(rot + i * math.pi / n), y + r * (1 if i % 2 else k) * .8 * math.sin(rot + i * math.pi / n)) for i in range(2 * n)], col, 8, False)
def drops(L, pts):
    for x, y, r, a in pts:
        with L.at(x, y, a, r / 20): L.shape([(0, -34), (14, -4), (12, 16), (0, 22), (-12, 16), (-14, -4)], (0, 0, .5), 7); L.flat(ell(-4, 6, 4, 6), WH)
def loose(L, draw, yel=(0, 0), red=(0, 0), run=0, seed=2, ink=(1, 1, 1)):
    """Print a tiger whose yellow and red have come away from his outline; run lets them drip that far."""
    T = Label(L.S, L.w, L.h); T.rect(0, 0, L.w, L.h, BLUE); draw(T); y, r, b, k = L.amounts(); ty, tr, tb, tk = T.amounts(); sc = L.S
    U = Label(L.S, L.w, L.h); draw(U); m = ((np.abs(tb - U.amounts()[2]) < .5) | (tk > .5)).astype(np.float32)             # drawn wherever the ground does not matter
    if run:
        q = gaussian_filter(np.random.default_rng(seed).standard_normal(L.W), 8 * sc); q = np.clip(.26 + .46 * q / q.std(), 0, 1) * run * sc; q2 = np.roll(q, int(17 * sc))
        def drip(a, q, o=None):
            o = a.copy()
            for i in range(3, int(run * sc), 3): o = np.maximum(o, np.pad(a, ((i, 0), (0, 0)))[:len(a)] * (q > i))
            return o
        ty, tr = drip(ty * m, q), drip(tr * m, q2)
    else: ty, tr = ty * m, tr * m
    ty, tr, tb = ty * ink[0], tr * ink[1], tb * ink[2]; mv = lambda a, d: nshift(a, (d[1] * sc, d[0] * sc), order=0) if any(d) else a
    return np.maximum(y * (1 - m), mv(ty, yel)), np.maximum(r * (1 - m), mv(tr, red)), b * (1 - m) + tb * m, np.maximum(k * (1 - m), tk)
def face(n, sc, o):
    o = dict(o); over, plates = o.pop("over", None), o.pop("amounts", None); L = Label(sc); ALL[n](L, **o); over and over(L); return print_(L, SETS[n], list(ALL).index(n) + 1, amounts=plates and plates(L))
