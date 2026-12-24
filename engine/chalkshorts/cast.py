"""The rubber-hose cast: every character stands with its feet at (0, 0) and takes hands, feet, eyes and a mouth as arguments.

  toon(c, "bear", x, y, s, near=(hx, hy), far=(hx, hy), eye="pie", mouth="smile", prop=bass)
Hands are in the character's own units (a bear is about 520 tall), y going up is negative. flip faces it left.
"""
import math
import numpy as np
from .shapes import K, WH, curve


# ---------- heads, about their own middle, looking right ----------
def h_bear(c, eye, mouth, look):
    g = c.lid = .20
    for x, y in ((-85, -73), (51, -105)):
        c.oval(x, y, 33, 32, g), c.oval(x + 3, y + 3, 17, 16, .72, 0)
    c.blob([(-23, -105), (65, -81), (101, -5), (69, 73), (-13, 97), (-89, 61), (-113, -9), (-89, -77)], g)
    c.blob([(23, 9), (95, -3), (143, 31), (137, 77), (71, 105), (1, 93), (-13, 51)], .90)
    if eye in ("squeeze", "shut", "faint", "sleep", "peek"):         # ink lines need something pale to sit on
        for x, y in ((-3, -27), (55, -35))[:1 if eye == "peek" else 2]:
            c.oval(x, y, 27, 27, .72, 0)
    c.eyes([(-3, -27), (55, -35)], 24, 36, eye, look)
    c.oval(117, 13, 25, 17, K, 0, 8), c.oval(112, 6, 9, 4, WH, 0, 8)
    c.mouth(73, 66, 74, mouth)


def h_fox(c, eye, mouth, look):
    g = c.lid = .52
    for p, q in (([(-73, -19), (-95, -135), (-7, -69)], [(-63, -41), (-79, -103), (-31, -69)]), ([(1, -71), (65, -147), (65, -31)], [(19, -67), (53, -107), (51, -47)])):
        c.shape(p, g), c.shape(q, K, 0)
    c.blob([(-5, -75), (57, -53), (87, 3), (69, 51), (15, 91), (-47, 71), (-81, 15), (-65, -47)], g)
    c.blob([(15, 25), (81, 5), (143, 31), (139, 51), (85, 77), (25, 93), (-31, 71), (-59, 31), (-25, 25)], WH)
    c.eyes([(-11, -19), (45, -25)], 24, 38, eye, look)
    c.oval(141, 29, 17, 13, K, 0), c.oval(137, 24, 6, 3, WH, 0)
    c.mouth(62, 62, 60, mouth)


EARS = dict(up=([(-22, -60), (-44, -150), (-40, -230), (-60, -290)], [(14, -66), (30, -160), (74, -214), (130, -190)]),
            fly=([(-22, -60), (-60, -160), (-54, -250), (-90, -320)], [(14, -66), (44, -160), (40, -250), (76, -318)]),
            droop=([(-26, -60), (-80, -130), (-140, -90), (-138, 10)], [(18, -64), (70, -140), (126, -100), (128, -6)]),
            back=([(-18, -56), (-50, -152), (-128, -192), (-202, -132)], [(8, -66), (12, -172), (-38, -252), (-132, -264)]))


def h_hare(c, eye, mouth, look, ears="up"):
    g = c.lid = .93
    for e in EARS[ears]:
        l = curve(e)
        c.raw(l, 40 + 9 * c.wk, K), c.raw(l, 40, g), c.raw(l[9:], 16, .62)
    c.blob([(0, -76), (60, -56), (82, 4), (54, 60), (-6, 78), (-62, 50), (-82, -6), (-58, -60)], g)
    c.eyes([(-18, -18), (42, -21)], 22, 33, eye, look)
    c.oval(42, 36, 37, 27, WH), c.oval(0, 42, 32, 25, WH), c.oval(18, 30, 22, 15, WH, 0)
    c.oval(32, 16, 14, 10, K, 0)
    if mouth in ("open", "o", "teeth", "gape"):
        c.mouth(22, 66, 54, mouth)
    if mouth != "gape":                                              # two front teeth; a gape has its own
        c.blob([(10, 60), (48, 58), (46, 90), (14, 92)], WH, 5), c.line([(29, 61), (29, 88)], 3.2, bend=False)
    for d in (-6, 4, 14):
        c.line([(66, 34 + d * .5), (106, 26 + d)], 2.8, bend=False)


def h_hog(c, eye, mouth, look):
    c.lid = .90
    c.blob([(-20, -84), (36, -62), (64, -14), (100, 10), (84, 36), (32, 56), (-30, 56), (-68, 10), (-62, -54)], .90)
    c.oval(-52, -70, 19, 18, .75), c.oval(-50, -68, 9, 8, .3, 0)
    c.eyes([(-10, -22), (36, -24)], 17, 26, eye, look)
    c.oval(98, 12, 14, 12, K, 0), c.oval(94, 7, 5, 3, WH, 0)
    c.mouth(38, 32, 40, mouth)


def h_mouse(c, eye, mouth, look):
    g = c.lid = .74
    c.blob([(20, -72), (52, -150), (112, -158), (104, -98), (56, -44)], g), c.blob([(34, -78), (60, -132), (96, -140), (90, -100), (56, -60)], .95, 0)
    c.blob([(-20, -50), (-66, -134), (-128, -130), (-116, -66), (-50, -22)], g), c.blob([(-32, -56), (-70, -114), (-110, -112), (-100, -72), (-54, -36)], .95, 0)
    c.blob([(-10, -72), (56, -48), (134, 18), (130, 42), (50, 62), (-40, 58), (-76, 2), (-58, -50)], g)
    c.eyes([(-8, -14), (46, -16)], 21, 32, eye, look)
    c.oval(134, 26, 18, 16, K, 0), c.oval(128, 20, 6, 4, WH, 0)
    for d in (-8, 4, 16):
        c.line([(92, 34 + d * .4), (138, 50 + d * 1.4)], 2.8, bend=False)
    c.mouth(46, 38, 44, mouth)


# ---------- bodies ----------
egg = lambda w, top, bot: [(0, top), (w * .7, top + 40), (w, (top + bot) * .5 + 15), (w * .72, bot - 22), (0, bot), (-w * .72, bot - 22), (-w, (top + bot) * .5 + 15), (-w * .7, top + 40)]
WHO = dict(bear=dict(g=.20, belly=.86, w=136, top=-370, bot=-62, head=(24, -432), h=h_bear, limb=25, shoe=(1.12, .30), near=(-84, -290), far=(98, -288), hip=54, mitt=1.12),
           fox=dict(g=.52, belly=WH, w=72, top=-268, bot=-62, head=(12, -330), h=h_fox, limb=16, shoe=(.95, .14), near=(-44, -212), far=(50, -210), hip=30, mitt=.88),
           hare=dict(g=.93, belly=None, w=76, top=-262, bot=-60, head=(8, -326), h=h_hare, limb=17, shoe=(1., .55), near=(-48, -208), far=(54, -206), hip=32, mitt=.9),
           mouse=dict(g=.74, belly=.93, w=70, top=-230, bot=-58, head=(8, -280), h=h_mouse, limb=17, shoe=(1.05, .9), near=(-46, -180), far=(50, -178), hip=30, mitt=1.05),
           sleeper=dict(g=.88, belly=None, w=142, top=-370, bot=-62, head=(24, -432), h=h_bear, limb=30, shoe=(1.12, .55), near=(-84, -290), far=(98, -288), hip=54, mitt=1.12),      # the bear, in his pyjamas
           hog=dict(g=.82, belly=None, w=100, top=-226, bot=-40, head=(24, -140), h=h_hog, limb=14, shoe=(.8, .36), near=(-46, -96), far=(74, -92), hip=36, mitt=.80))


def spines(c, x, y, r0, r1, g=.12):
    """A ring of hedgehog spines round (x, y), from r0 out to r1."""
    a = np.linspace(0, 2 * np.pi, 46, endpoint=False)
    q = np.where(np.arange(46) % 2, r0, r1 + 8 * np.sin(np.arange(46) * 2.1))
    c.shape(np.c_[x + np.cos(a) * q, y + np.sin(a) * q * .94], g)


def toon(c, who, x, y, s=1., flip=False, rot=0, eye="pie", mouth="smile", look=(.24, .02), near=None, far=None, feet=None, head=(0, 0, 0), prop=None, behind=None, sx=1., sy=1., bald=False, dy=0, armless=False, jaw=1., bite=None, **k):
    """near and far are (x, y[, bend[, kind[, angle]]]) for the hand; feet is ((x, y[, tilt]), (x, y[, tilt])), far one first.
    mouth="gape" opens the whole jaw, jaw (0 to 1) says how far, and bite(c) is drawn going into it, from the middle of the mouth."""
    w = WHO[who]
    eye, sx, sy, head = c.alive(len(who) + ord(who[0]) % 7, eye, sx, sy, head)
    hand = lambda h, d: tuple(h or d) + (None,) * (5 - len(h or d))
    with c.at(x, y + dy, s, rot, flip, sx, sy):
        if who == "fox":
            c.blob([(-40, -80), (-104, -86), (-152, -150), (-160, -240), (-128, -320), (-100, -262), (-70, -236), (-58, -160), (-24, -110)], w["g"])
            c.blob([(-128, -320), (-100, -262), (-84, -248), (-108, -230), (-126, -242), (-144, -222), (-158, -244)], WH, 5)
        if who == "mouse":
            c.swell([(-40, -80), (-120, -70), (-160, -130), (-220, -100), (-250, -150)], 11)
        if who == "hog" and not bald:
            spines(c, -26, -128, 96, 142)
        if behind:
            behind(c)

        def arm(which, bend0):
            if armless:                                              # somebody else is drawing them
                return
            hx, hy, b, kind, ang = hand(near if which == "near" else far, (w[which][0] + (-50 if which == "near" else 60), w[which][1] + (54 if who == "hog" else 130)))
            e = c.hose(w[which], (hx, hy), bend0 if b is None else b, w["limb"], w["g"])
            c.mitt(hx, hy, w["mitt"], e if ang is None else ang, kind or "grip", 1 if abs(e) < 90 else -1)
        arm("far", 22)
        ft = [tuple(f) + (0,) * (3 - len(f)) for f in (feet or ((w["hip"] * 1.35, -4, 0), (-w["hip"] * 1.35, 0, 0)))]
        for i, (fx, fy, t) in enumerate(ft):
            q = 1 if i == 0 else -1
            hip, k_ = (q * w["hip"], w["bot"] - 26), w["shoe"][0]
            dx, dy = -14 * k_, -34 * k_
            a = math.radians(t)
            an = (fx + dx * math.cos(a) - dy * math.sin(a), fy + dx * math.sin(a) + dy * math.cos(a))
            c.hose(hip, an, -13 * q, w["limb"] * 1.05, w["g"]), c.shoe(fx, fy, k_, t, w["shoe"][1])
        c.blob(egg(w["w"], w["top"], w["bot"]), w["g"])
        if w["belly"]:
            c.blob([(p[0] * .62 + w["w"] * .18, (p[1] - w["bot"]) * .74 + w["bot"] - 14) for p in egg(w["w"], w["top"], w["bot"])], w["belly"], 0)
        if who == "hog" and bald:                                    # what was under there all along
            for a, b in ((-60, -170), (-76, -110), (-44, -70), (-20, -205), (-84, -140)):
                c.oval(a, b, 3.5, 3.5, .4, 0)
        with c.at(w["head"][0] + head[0], w["head"][1] + head[1], 1, head[2]):
            c.jaw, c.bite = jaw, bite
            w["h"](c, eye, mouth, look, **k)
            c.jaw, c.bite = 1., None
        if who == "fox":
            c.blob([(-52, -268), (0, -248), (54, -262), (58, -238), (0, -220), (-56, -240)], .10, 5.5, .85)
            c.blob([(-44, -258), (-96, -282), (-142, -254), (-138, -228), (-94, -252), (-46, -234)], .10, 5.5, .85), c.line([(-80, -270), (-82, -252)], 9, .9, False), c.line([(-116, -260), (-113, -244)], 9, .9, False)
        if who == "hare":
            c.blob([(6, -244), (-28, -262), (-30, -222)], K, 4), c.blob([(6, -244), (40, -258), (42, -218)], K, 4), c.oval(6, -242, 8, 9, .6, 3)
        if prop:
            prop(c)
        arm("near", -26)


def whale(c, x, y, s=1., flip=False, rot=0, eye="pie", mouth="smile", look=(.2, .02), near=None, far=None, tuba=False, sx=1., sy=1., cheeks=0, prop=None, dy=0):
    """Sits on its own tail. The blowhole is at (20, -506). tuba=True puts one round it."""
    g = c.lid = .16
    eye, sx, sy, _ = c.alive(3, eye, sx, sy, (0, 0, 0))
    hand = lambda h, d: tuple(h or d) + (None,) * (5 - len(h or d))
    with c.at(x, y + dy, s, rot, flip, sx, sy):
        if tuba:                                                     # the horn goes over the shoulder
            for w_, v in ((58 + 9 * c.wk, K), (58, .78)):
                c.raw(curve([(-150, -90), (-262, -200), (-262, -390), (-216, -520)]), w_, v)
            c.oval(-196, -604, 150, 122, .78, 7.5, -14), c.oval(-190, -604, 112, 88, .10, 5, -14), c.swell([(-326, -628), (-292, -700), (-214, -724)], 10, WH)
        c.blob([(-90, -70), (-190, -60), (-262, -96), (-300, -150), (-272, -168), (-206, -140), (-110, -160)], g)
        c.blob([(-282, -140), (-330, -138), (-392, -176), (-404, -236), (-350, -218), (-306, -186), (-280, -226), (-232, -258), (-226, -204), (-254, -156)], g)
        fx, fy, b, kind, ang = hand(far, (290, -120))
        c.hose((176, -196), (fx, fy), 24 if b is None else b, 25, g)
        c.mitt(fx, fy, 1.15, 40 if ang is None and far is None else (ang if ang is not None else math.degrees(math.atan2(fy + 196, fx - 176))), kind or "grip")
        c.blob([(-140, -8), (-196, -170), (-170, -370), (-50, -494), (100, -494), (206, -400), (224, -270), (196, -120), (130, -6), (0, 6)], g)
        q = 16 * cheeks
        c.blob([(-30, -8), (-16, -130), (18, -222 - q), (110, -262 - q), (222, -280 - q), (232 + q, -200), (196, -90), (130, -8), (40, 4)], WH, 6)
        for u in (0, 1, 2):                                          # pleats
            c.swell([(24 + 46 * u, -186 + 10 * u), (30 + 46 * u, -110), (24 + 40 * u, -30)], 6, .45)
        if eye in ("squeeze", "shut", "faint"):
            c.oval(62, -352, 34, 34, .72, 0), c.oval(148, -358, 32, 34, .72, 0)
        c.eyes([(62, -350), (148, -356)], 34, 52, eye, look)
        c.blob([(-14, -500), (20, -518), (54, -500), (20, -490)], .42, 5)
        if cheeks:
            c.oval(196, -222, 44, 40, WH, 6), c.oval(66, -206, 40, 36, WH, 6), c.oval(140, -206, 58, 26, WH, 0), c.oval(148, -204, 12, 10, K, 0)
            c.swell([(88, -238), (106, -222), (106, -196)], 5), c.swell([(172, -254), (158, -230), (160, -206)], 5)
        elif not tuba:
            c.mouth(130, -196, 92, mouth)
        if tuba:
            for w_, v in ((34 + 9 * c.wk, K), (34, .78)):
                c.raw(curve([(-150, -92), (-40, -52), (110, -48), (208, -90), (232, -160), (196, -214), (150, -210)]), w_, v)
            c.oval(146, -210, 14, 19, .9, 5.5, 12)
            for u in (0, 1, 2):
                c.oval(16 + 44 * u, -76 + 2 * u, 14, 11, WH, 5), c.line([(16 + 44 * u, -72), (16 + 44 * u, -48)], 8)
        if prop:
            prop(c)
        nx, ny, b, kind, ang = hand(near, (-20, -60) if not tuba else (30, -92))
        e = c.hose((-104, -214), (nx, ny), -40 if b is None else b, 25, g)
        c.mitt(nx, ny, 1.15, e if ang is None else ang, kind or "grip", 1 if abs(e) < 90 else -1)


def snail(c, x, y, s=1., flip=False, eye="pie", look=(.3, 0), mouth="smile", near=None, prop=None, hat=True, rot=0, sx=1., sy=1.):
    """Goes at its own pace, facing right. About 330 tall in the hat."""
    g = c.lid = .84
    eye, _, _, _ = c.alive(5, eye, 1, 1, (0, 0, 0))
    with c.at(x, y, s, rot, flip, sx, sy):
        c.blob([(-210, -4), (-150, -34), (-20, -46), (60, -60), (96, -140), (120, -196), (176, -206), (204, -160), (190, -80), (180, -20), (150, 0), (0, 4)], g)
        for k in range(6):
            c.line([(-120 + 46 * k, -2), (-112 + 46 * k, -14)], 4, bend=False)
        c.oval(-52, -138, 118, 112, .40)
        t = np.linspace(0, 4.6 * np.pi, 120)
        r = 96 * (1 - t / t[-1]) ** .9
        c.raw(np.c_[-52 + np.cos(t + .6) * r, -138 + np.sin(t + .6) * r * .95], 10 * c.wk, K)
        c.swell([(-140, -180), (-104, -222), (-50, -234)], 10, .75)
        for ex, ey, bx in ((112, -290, 130), (182, -300, 168)):
            c.hose((bx, -190), (ex, ey), 8, 13, g)
        if eye in ("shut", "squeeze"):                               # the lids are still there to hold the hat up
            c.oval(112, -300, 27, 36, g), c.oval(182, -308, 27, 36, g)
        c.eyes([(112, -300), (182, -308)], 27, 36, eye, look)
        c.mouth(166, -136, 52, mouth)
        if hat:                                                      # a bowler, for errands
            with c.at(150, -348, 1, 6):
                c.blob([(-50, 2), (-46, -46), (0, -68), (46, -46), (50, 2)], .12), c.blob([(-52, -14), (0, -10), (52, -14), (51, 2), (0, 6), (-51, 2)], .7, 4)
                c.blob([(-84, -4), (-40, 4), (40, 4), (84, -4), (60, 16), (0, 18), (-60, 16)], .12), c.swell([(-30, -36), (-14, -54), (6, -58)], 7, .7)
        if prop:
            prop(c)
        if near:
            nx, ny, b, kind, ang = tuple(near) + (None,) * (5 - len(near))
            e = c.hose((110, -84), (nx, ny), 20 if b is None else b, 14, g)
            c.mitt(nx, ny, .9, e if ang is None else ang, kind or "grip")


# ---------- instruments, in their player's own units ----------
def bass(c, o=0.):
    """For the bear: stands on its spike at (150, 0). Neck hand (196, -372), bow hand (90, -196)."""
    with c.at(150, 0, 1, 9):
        c.line([(0, -20), (0, 0)], 9, bend=False)
        c.blob([(0, -300), (54, -290), (70, -240), (46, -196), (62, -160), (100, -96), (84, -30), (0, -14), (-84, -30), (-100, -96), (-62, -160), (-46, -196), (-70, -240), (-54, -290)], .62)
        c.swell([(-76, -70), (-70, -110), (-46, -150)], 8, .88)
        for q in (-1, 1):
            c.swell([(q * 42, -186), (q * 30, -160), (q * 46, -130), (q * 34, -108)], 7)
        c.shape([(-13, -500), (13, -500), (17, -170), (-17, -170)], .12, 5)
        for d in (-8, 0, 8):
            c.line([(d * .7, -500), (d, -84)], 2, .9, False)
        c.blob([(-26, -96), (26, -96), (30, -80), (-30, -80)], .9, 4)
        c.line([(0, -500), (2, -528), (24, -540), (32, -522), (18, -514)], 13)
        for q in (-1, 1):
            c.line([(q * 10, -508), (q * 30, -508)], 6, bend=False), c.oval(q * 34, -508, 7, 9, .9, 4)
    c.line([(40 + o, -214 + .23 * o), (250 + o, -166 + .23 * o)], 7, .92, False), c.line([(40 + o, -206 + .23 * o), (250 + o, -158 + .23 * o)], 3, bend=False)


def fiddle(c, o=0.):
    """For the hare. Neck hand (200, -232), bow hand (70, -128)."""
    with c.at(66, -206, 1, -10):
        c.blob([(-26, -4), (-8, -34), (24, -28), (44, -36), (66, -20), (68, 14), (44, 28), (24, 20), (-8, 28)], .42)
        c.shape([(50, -8), (128, -7), (128, 7), (50, 8)], .10, 4), c.oval(136, 0, 10, 10, .42, 5)
        c.line([(0, 0), (126, 0)], 2, .9, False)
        for q in (-1, 1):
            c.swell([(18, q * 14), (27, q * 10), (36, q * 15)], 5)
    a, b = .39 * o, -.92 * o
    c.line([(66 + a, -112 + b), (140 + a, -286 + b)], 7, .95, False), c.line([(73 + a, -110 + b), (147 + a, -283 + b)], 3, bend=False)


def cymbal(c, x, y, rot, k=1.):
    """One cymbal, seen nearly edge on, held at its middle (x, y). 74 tall each way."""
    with c.at(x, y, k, rot):
        c.oval(0, 0, 24, 74, .86), c.oval(2, 0, 15, 54, .74, 0), c.oval(4, 0, 9, 20, .92, 5), c.swell([(-10, -48), (-14, -10), (-11, 30)], 6, WH)


def cymbals(c):
    """A pair, far apart, for hands at (192, -140) and (-124, -150)."""
    cymbal(c, 192, -140, 10), cymbal(c, -124, -150, -170)


def triangle(c, x, y, k=1., rot=0, string=True):
    """About 90 across, hanging from a string; hold it at (x, y - 84 * k)."""
    with c.at(x, y, k, rot):
        if string:
            c.line([(0, -46), (0, -84)], 3.5, bend=False)
        p = [(10, 38), (46, 38), (0, -46), (-46, 38), (-8, 38)]
        c.line(p, 17, bend=False), c.line(p, 8, WH, False)


def notes(c, spots):
    """Music in the air: spots is ((x, y, size, rot, two joined or one), ...)."""
    for x, y, k, r, two in spots:
        with c.at(x, y, k, r):
            for u in ((0, 46) if two else (0,)):
                c.oval(u, 0, 15, 11, K, 0, -20), c.line([(u + 13, -4), (u + 13, -62)], 6, bend=False)
            c.line([(13, -60), (59, -60)], 13, bend=False) if two else c.swell([(13, -62), (32, -50), (30, -28)], 9)


# ---------- clothes ----------
_between = lambda a, b, q: [(p[0] + (r[0] - p[0]) * q, p[1] + (r[1] - p[1]) * q) for p, r in zip(a, b)]
HANG = [(70, -90), (44, -150), (-20, -186), (-100, -196), (-172, -164), (-212, -104), (-222, -58), (-190, -60), (-172, -100), (-136, -128), (-110, -112), (-100, -62), (-40, -84), (20, -98)]
FLY = [(70, -90), (54, -150), (38, -200), (24, -246), (14, -284), (8, -314), (-12, -330), (-32, -310), (-52, -266), (-70, -210), (-84, -146), (-100, -62), (-40, -84), (20, -98)]
LIE = [(70, -90), (52, -132), (14, -162), (-44, -176), (-110, -170), (-168, -150), (-204, -130), (-204, -104), (-160, -110), (-124, -114), (-106, -98), (-100, -62), (-40, -84), (20, -98)]


def nightcap(c, hx=0, hy=0, hr=0, flop=0.):
    """Goes on the sleeper's head, in his own units; flop is how far the end of it has flown up."""
    with c.at(24 + hx, -432 + hy, 1, hr):
        p = _between(HANG, FLY, flop) if flop >= 0 else LIE
        c.blob(p, .93), c.oval((p[6][0] + p[7][0]) / 2, (p[6][1] + p[7][1]) / 2 + (14 * (1 - 2 * flop) if flop >= 0 else 0), 27, 26, .99)
        l = curve([(-106, -50), (-62, -92), (10, -108), (82, -78)])
        c.raw(l, 46, K), c.raw(l, 33, .70)


def pyjamas(c, hx=0, hy=0, hr=0, flop=0.):
    c.swell([(38, -316), (58, -230), (54, -100)], 5, .45)
    for v in (-262, -204, -146):
        c.oval(74, v, 9, 10, .3, 4)
    c.shape([(36, -322), (-34, -330), (-10, -282)], .70, 5), c.shape([(36, -322), (104, -330), (84, -280)], .70, 5)
    nightcap(c, hx, hy, hr, flop)
