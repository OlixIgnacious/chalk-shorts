"""The Matchbox Tiger: the shelf, and every shot as one still. The way up:  fish -> MANGO
                                                                          moon <- train
                                                                          TIGER -> elephant"""
import functools
import math
import cairo
import numpy as np
from scipy.ndimage import gaussian_filter
from chalkshorts.litho import *
from chalkshorts.litho import blur, light, noise, nshift, plank, poly, wall
from chalkshorts.litho_cast import *
from chalkshorts.litho_cast import BLUE, SEA

WD, XS, YS = 372, (92, 574), (642, 1238, 1834); BH = WD * LH / LW
PLACE = dict(machhli=(0, 0), aam=(1, 0), chand=(0, 1), rail=(1, 1), bagh=(0, 2), hathi=(1, 2)); TURN = dict(machhli=-.5, aam=.4, chand=.3, rail=-.3, bagh=-.4, hathi=.5)
centre = lambda n: (XS[PLACE[n][0]] + WD / 2, YS[PLACE[n][1]] - BH / 2)

def shelf_view(cam, faces={}, skip=(), lit=None, after=None, bulb_at=None):
    """cam = (x, y, zoom) on the shelf; faces[name] = dict of label arguments, `over` draws on top, `amounts` replaces the plates."""
    cx, cy, z = cam; to = lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2); S = Scene(wall(23))
    for y in YS: Y = to(0, y)[1]; -200 < Y < H + 200 and plank(S, Y, y, 60 * z ** .6, 34 * z ** .6)
    for n, (c, r) in PLACE.items():
        x, y = to(XS[c], YS[r]); w = WD * z
        if n in skip or x > W or x + w * 1.12 < 0 or y < 0 or y - w * 1.5 > H: continue
        box(S, face(n, max(1., w / LW * 1.35), faces.get(n, {})), x, y, w, TURN[n])
    after and after(S, to); im = light(S.im, *(lit or (W * .55, H * .4)), 1500); return bulb(im, *bulb_at) if bulb_at else im

# --- the shots ---------------------------------------------------------------------------------------------------------
def s1(look=(.85, -.75), mouth="lick"): x, y = centre("bagh"); return shelf_view((x + 24, y - 38, 2.12), dict(bagh=dict(look=look, mouth=mouth)), lit=(430, 500))
def s2(glow=True):
    def dream(L):
        for i in range(10): a = i * math.pi / 5; L.line([(346 + 265 * math.cos(a), 552 + 265 * math.sin(a)), (346 + 288 * math.cos(a), 552 + 288 * math.sin(a))], [9, 3])
    im = shelf_view((540, 960, 1), lit=(790, 330))
    if not glow: return im
    yy, xx = np.mgrid[0:H * Q, 0:W * Q] / Q; k = np.exp(-(np.hypot(xx - 775, yy - 375) / 330) ** 2)[..., None]; return im * (.62 + .62 * k)
def s3(e=0, elook=(-.6, .45), eeyes="shock"): g = lambda x: put(lambda L: leap(L, (1, -.5), "smile"), x + e, 770, s=.8); return shelf_view((556, 1270, 1.2), dict(bagh=dict(gone=True, over=g(700)), hathi=dict(over=g(0), look=elook, eyes=eeyes, trunk=[(350, 604), (356, 680), (420, 730), (500, 700), (520, 620), (480, 570)])), lit=(540, 900))
def s4(spray=True):
    wet = put(lambda L: pose(L, [[(-70, -290), (-150, -250), (-176, -170)], [(70, -290), (150, -250), (176, -170)]], [[(-52, -110), (-66, -60), (-72, -14)], [(52, -110), (66, -60), (72, -14)]], (0, 0), "shut", "tight", 9), 196, 812, 0, .74, -1)
    def body(L):
        with L.at(236, 176, 0, .8): elephant(L, (-.9, .1), [(350, 604), (344, 700), (290, 764), (216, 730), (190, 630), (128, 556)], "half")
    def jet(L):
        L.shape(ribbon(opened([(334, 612), (306, 586), (284, 566)]), [34, 52, 74]), WH, 8, False); [L.line([(328 + d, 606 - d), (290 + d * 1.6, 566 - d * 1.6)], [4, 9], BLUE) for d in (-10, 8)]; burst(L, 272, 546, 84, WH, 11, .6); [L.line([(272 + 26 * math.cos(a), 546 + 20 * math.sin(a)), (272 + 52 * math.cos(a), 546 + 40 * math.sin(a))], [3, 10], BLUE) for a in np.linspace(0, 6.28, 8)[:-1]]
        drops(L, [(98, 330, 20, -40), (330, 440, 20, 40), (306, 340, 17, 26), (196, 268, 22, 0), (250, 300, 13, 14), (352, 512, 13, 70)])
    def run(L):
        a = loose(L, wet, run=250); K = Label(L.S); K.rect(0, 0, LW, LH, (1, 1, 0)); jet(K); y, r, b, k = K.amounts(); m = ((y < .5) | (r < .5) | (k > .5)).astype(np.float32); return tuple(p * (1 - m) + q * m for p, q in zip(a, (y, r, b, k)))
    hello = put(lambda L: pose(L, [[(-70, -290), (-150, -330), (-176, -420)], [(70, -290), (140, -230), (120, -160)]], [[(-52, -110), (-66, -60), (-72, -14)], [(52, -110), (66, -60), (72, -14)]], (-.8, 0), "smile", "open", 6), 196, 812, 0, .74, -1)
    x, y = centre("hathi"); return shelf_view((x + 6, y - 6, 2.5), dict(hathi=dict(body=body, amounts=run) if spray else dict(body=body, over=hello)))
def s5(e=0):
    up = lambda y: put(lambda L: leap(L, (.9, -.5), "wide", "shock", 74), 350, y, -90, .92)
    def low(L):
        L.shape(ribbon(opened([(214, 318), (270, 330), (340, 372)]), [36, 60, 120]), WH, 9, False); burst(L, 350, 392 + e * .3, 128, WH, 12, .62); [L.line([(350 + 34 * math.cos(a), 392 + 28 * math.sin(a)), (350 + 84 * math.cos(a), 392 + 66 * math.sin(a))], [3, 11], BLUE) for a in np.linspace(.2, 6.48, 11)[:-1]]; up(-10 + e)(L); drops(L, [(520, 330, 24, 60), (560, 420, 18, 90), (200, 240, 18, -40), (500, 236, 17, 40)])
    return shelf_view((760 + 8, 1262, 2.02), dict(hathi=dict(over=low, look=(0, -.4), trunk=[(350, 604), (340, 700), (240, 740), (132, 670), (112, 500), (150, 350), (206, 316)], eyes="half"), rail=dict(over=up(990 + e))), lit=(540, 760))
def s6(k=2):
    """k 0: phew. 1: is something behind me? 2: yes. 3: it is very close."""
    fl = lambda L: pose(L, [[(-70, -290), (-170, -330), (-206, -430)], [(70, -290), (170, -320), (214, -400)]], [[(-52, -110), (-86, -60), (-70, 6)], [(52, -120), (120, -110), (112, -36)]], (-.2, -.9), "wide", "shock", 7, tl=[(70, -120), (160, -60), (240, -110), (250, -200), (300, -230)])
    st = lambda L: pose(L, [[(-70, -290), (-140, -230), (-128, -150)], [(70, -290), (140, -230), (128, -150)]], [[(-52, -110), (-60, -60), (-62, -14)], [(52, -110), (60, -60), (62, -14)]], (-1, -.5) if k else (0, 0), "shut" if k else "smile", "open" if k else "happy", -6 if k else 5)
    s_, dx, dy = ((.62, -40, 0), (.86, -50, 0), (1.2, -64, 14), (1.72, -70, 150))[k]; xf = (350 * (1 - s_) + dx, 830 * (1 - s_) + dy, (0, 0, -3, 4)[k], s_)
    def go(L):
        if k < 2: put(st, 470, 862, 0, .62)(L)
        else: put(fl, (0, 0, 476, 452)[k], 872, (0, 0, 5, -5)[k], .62)(L)
        if k == 2: L.word("छुक छुक!", 236, 262, 74, RE, edge=7)
    x, y = centre("rail"); return shelf_view((x + 6, y - 6, 2.5 if k < 3 else 2.7), dict(rail=dict(xf=xf, eyes=((0, 0), (.6, .3), (.7, .6), (.6, .9))[k], over=go)))
def s7(): g = lambda x: put(lambda L: leap(L, (.9, .1), "wide", "shock"), x, 640, sx=-1); return shelf_view((540, 990, 1.12), dict(rail=dict(over=g(0)), chand=dict(over=g(700), awake=False), bagh=dict(gone=True)), lit=(540, 800))
def s8(k=0):
    """Tiptoe, left foot, right foot (0, 1); and into a star (2)."""
    A = [[(-44, -112), (-50, -62), (-40, -16)], [(46, -122), (132, -146), (146, -74)]]; B = [[(-46, -122), (-20, -146), (30, -86)], [(44, -112), (56, -62), (66, -16)]]
    paws = [[(-70, -290), (-30, -232), (60, -262)], [(70, -290), (128, -238), (166, -290)]] if k < 2 else [[(-70, -290), (-160, -310), (-196, -390)], [(70, -290), (160, -310), (196, -390)]]
    tip = lambda L: pose(L, paws, (A, B, A)[k], (.95, -.7) if k < 2 else (0, .9), "shut" if k < 2 else "wide", "open" if k < 2 else "shock", (-9, 7, 0)[k], tl=[(-70, -120), (-150, -96), (-196, -150), (-190, -226), (-232, -262)])
    x0, y0 = ((190, 768), (232, 756), (262, 768))[k]
    def go(L):
        if k == 2: burst(L, x0 + 106, y0 - 30, 74, YE, 10, .55); star(L, x0 + 106, y0 - 30, 30, WH, 5, .45, 6)
        put(tip, x0, y0, 0, .72)(L)
        if k == 2: L.word("टन!", 500, 700, 120, YE, edge=8)
        else: L.word("ख़र्र...", 512, 690, 70, YE, edge=6)
    x, y = centre("chand"); return shelf_view((x + 6, y - 6, 2.5), dict(chand=dict(awake=False, over=go)))
def s9(k=1):
    """0: a label, sir, nothing but a label. 1: it is not looking away. 2: it is."""
    def go(L):
        put(lambda L: sit(L, ((0, 0), (.95, -.4), (.9, -.3))[k], ("shut", "smile", "smile")[k], 0, ("open", "open", "happy")[k]), 206, 822, 0, .74)(L)
        if k == 1: drops(L, [(96, 430, 19, 0), (330, 470, 15, 12)])
    x, y = centre("chand"); return shelf_view((x - 10, y + 14, 3.0), dict(chand=dict(over=go, awake=k < 2)))
def s10(k=1):
    def go(L):
        x, y = ((176, 830), (236, 700), (250, 690))[k]; put(lambda L: leap(L, (1, -.25), "puff" if k < 2 else "wide", "shock", 30), x, y, -34, .58)(L)
        if k == 2: [L.shape(ell(a, c, r), WH, 7) for a, c, r in ((168, 512, 44), (150, 420, 32), (214, 372, 24), (160, 326, 18), (238, 300, 13))]; L.line([(142, 506), (150, 488), (166, 480)], [3, 8, 3], SEA)
        else: [L.shape(ell(a, c, r), WH, 6) for a, c, r in ((300, 432, 16), (332, 386, 11), (296, 344, 20))[:3 if k else 0]]
    x, y = centre("machhli"); return shelf_view((x + 6, y - 6, 2.5), dict(machhli=dict(xf=((286, 30, 0, .66), (286, 30, 0, .66), (262, 6, -5, .74))[k], look=((-16, 20), (-16, 14), (-20, 6))[k], over=go)))
def hug(L, line=False, eyes="happy", mouth="smile", bite=0, look=(0, 0), nod=0., bob=0.):
    """Sitting beside the mango with it in his lap. Far arm and far leg pass behind it; only the near ones cross in front."""
    tail(L, [(200, 800), (104, 812), (62, 744), (92, 676), (62, 616)], w=(32, 32, 31, 30, 28, 24))
    arm(L, [(410, 540), (520, 528), (590, 572), (596, 650)], [70, 66, 60, 50], 3, -1); arm(L, [(400, 770), (510, 806), (580, 822)], [80, 66, 54], 0); hand(L, 594, 818, -62, .92, -1)
    def back(): [stripe(L, [(112, y - 10), (160, y + 4), (196, y)], 19) for y in (640, 694, 748)]
    L.shape([(166, 470), (380, 470), (450, 640), (430, 800), (300, 846), (176, 830), (130, 740), (136, 590)], OR, 9, inside=back)
    with L.at(396, 672, -4, .92): mango(L, bite, False)
    hand(L, 582, 652, 62, .98, 1)
    arm(L, [(204, 776), (262, 826), (330, 832)], [92, 72, 54], 0); hand(L, 352, 828, -84, 1, -1)
    with L.at(246 + bob * .4, 398 + bob, 9 + nod, .90): head(L, look, mouth, eyes=eyes)
    p = [(196, 610), (222, 706), (318, 742)] if bite else [(200, 572), (240, 664), (344, 690)]
    arm(L, p, [84, 70, 52], 2, 1); hand(L, p[-1][0] + 22, p[-1][1] + 3, -80, 1.04, -1)
def s12(k=2):
    def hearts(L):
        for x, y, r, a in ((112, 262, .9, -14), (440, 286, 1.25, 12), (572, 350, .85, 20)):
            with L.at(x, y, a, r): L.shape([(0, 26), (-30, -4), (-26, -28), (-8, -28), (0, -14), (8, -28), (26, -28), (30, -4)], RE, 7)
    def art(L): k == 2 and hearts(L)
    x, y = centre("aam"); return shelf_view((x + 6, y - 6, 2.5), dict(aam=dict(art=art, amounts=lambda L: loose(L, hug, (-13, 9) if k > 1 else (-40, 22), (10, -8), ink=((0, 0, 0), (1, 0, 0), (1, 1, 1))[k]))))
SKIN, SKD, LN = "#A9683F", "#85492C", "#1E1416"
def s13(k=1):
    im = {}
    def grab(S, to):
        x, y = to(XS[1], YS[0]); z = 1.5; w = WD * z; x0, y0 = x, y
        if k: x -= 46; y -= 118
        a = face("aam", w / LW * 1.35, dict(art=lambda L: hug(L, eyes="shock", mouth="wide", look=(.6, .9)) if k else hug(L, eyes="open", mouth="shut", look=(1, .5))))
        if k == 2:                                                                          # a clean patch in the dust
            S.shade(S.layer(lambda c: poly(c, [(x0, y0), (x0 + w, y0), (x0 + w * 1.11, y0 - w * .06), (x0 + w * .11, y0 - w * .06)], "#000000")), 3, 0, 0, .28); return
        def ink(c, p, col, lw=8): c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*rgb(LN)); c.stroke()
        hx, hy = x + w * 1.05 + (0 if k else 190), y - 250 + (0 if k else 70)                                                    # where the palm meets the box's right edge
        def back(c):
            ink(c, closed([(hx - 70, hy - 150), (hx + 60, hy - 170), (hx + 170, hy - 60), (hx + 330, hy + 170), (hx + 420, hy + 420), (hx + 120, hy + 420), (hx + 40, hy + 190), (hx - 70, hy + 120)]), SKIN)
        def thumb(c):
            p = closed([(hx + 150, hy + 40), (hx + 40, hy + 24), (hx - 70, hy + 10), (hx - 150, hy + 18), (hx - 178, hy + 52), (hx - 150, hy + 88), (hx - 60, hy + 104), (hx + 20, hy + 150), (hx + 90, hy + 250), (hx + 220, hy + 260), (hx + 240, hy + 130)]); ink(c, p, SKIN)
            c.move_to(hx + 110, hy + 30); c.line_to(hx + 200, hy + 90); c.line_to(hx + 250, hy + 200); c.line_to(hx + 200, hy + 270); c.line_to(hx + 100, hy + 255); c.line_to(hx + 70, hy + 190); c.close_path(); c.set_source_rgb(*rgb(SKIN)); c.fill()
            ink(c, closed([(hx - 172, hy + 50), (hx - 150, hy + 26), (hx - 108, hy + 28), (hx - 98, hy + 52), (hx - 112, hy + 74), (hx - 152, hy + 78)]), "#E3B08C", 5); [(c.move_to(hx - 18 + d, hy + 32), c.curve_to(hx - 8 + d, hy + 48, hx - 8 + d, hy + 66, hx - 20 + d, hy + 84), c.set_line_width(4), c.set_source_rgb(*rgb(SKD)), c.stroke()) for d in (0, 16)]
            sl = [(hx + 96, hy + 330), (hx + 390, hy + 210), (hx + 700, hy + 700), (hx + 300, hy + 900)]; ink(c, sl, "#F0E9DA", 9); ink(c, [(hx + 80, hy + 318), (hx + 384, hy + 194), (hx + 414, hy + 262), (hx + 112, hy + 392)], "#FFFDF5", 9)
            for i in range(1, 6): c.move_to(hx + 112 + i * 48, hy + 392 - i * 22); c.line_to(hx + 250 + i * 70, hy + 860 - i * 30); c.set_line_width(5); c.set_source_rgb(*rgb("#7FA3B8")); c.stroke()
        b = S.layer(back); t = S.layer(thumb)
        if k: S.shade(b, 22, 26, 30, .5); S.over(b); box(S, a, x, y, w, 4.5); S.over(t)
        else: box(S, a, x, y, w, TURN["aam"]); S.shade(b, 26, -40, 24, .6); S.over(b); S.over(t)
    return shelf_view((700, 460, 1.5), dict(), skip=("aam",), after=grab, lit=(700, 700))
def s14(k=1):
    art = lambda L: clipbox(L, lambda: put(lambda L: elephant(L, (.75, 0), tache=True), 30, 8, 0, .96)(L))
    return shelf_view((556, 1270, 1.2), dict(bagh=dict(gone=True, over=art) if k else dict(gone=True), hathi=dict(gone=True) if k else dict(look=(-1, 0))), skip=("aam",), lit=(300, 900))
def s15(k=2):
    y, x = np.mgrid[0:H * Q, 0:W * Q].astype(np.float32) / Q; im = np.ones((H * Q, W * Q, 3), np.float32) * np.array(rgb("#E9DFCB"), np.float32); st = lambda u, p, w: ((u % p) < w).astype(np.float32)[..., None]
    for u, p, w, c, dk in ((x + 12 * np.sin(y / 260), 150, 46, "#3E6E8E", .6), (y, 150, 46, "#3E6E8E", .6), (x + 12 * np.sin(y / 260) - 88, 150, 10, "#C1452F", .75), (y - 88, 150, 10, "#C1452F", .75)): im *= 1 - st(u, p, w) * dk * (1 - np.array(rgb(c), np.float32))
    weave = noise((.6, 2.2), 5) + noise((2.2, .6), 6); im *= (1 + .035 * weave + .05 * noise((90, 50), 7))[..., None]; S = Scene(im); cloth = im.copy()
    def words(L):
        hug(L, eyes=("happy", "open", "half")[k], mouth=("wide", "chew", "chew")[k], bite=k > 0, look=((0, 0), (.5, -.8), (0, .15))[k]); k == 2 and L.word("काग़ज़...", 516, 296, 72, WH, edge=6)
    box(S, face("aam", 1.4, dict(art=words)), 190, 1410, 650, -5)
    P = [(120, 1236), (930, 1236), (930, 1800), (525, 1920), (120, 1800)]; mask = S.layer(lambda c: poly(c, P, "#FFFFFF")); S.shade(mask, 14, 0, -10, .55); a = mask[..., 3:]; pk = np.roll(cloth, (38 * Q, 52 * Q), (0, 1)) * 1.05; S.im = S.im * (1 - a) + pk * a
    def seams(c):
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(7); c.set_source_rgba(.1, .12, .18, .6); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.stroke(); c.set_dash([18, 12]); c.set_line_width(4.5); c.set_source_rgb(*rgb("#FBF6EA")); q = [(138, 1256), (912, 1256), (912, 1788), (525, 1898), (138, 1788)]; c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path(); c.stroke(); c.move_to(138, 1316); c.line_to(912, 1316); c.stroke()
    S.over(S.layer(seams)); im = light(S.im, 540, 700, 1500)
    return im

def leap_still(lag=1., at=(318, 884), yo=None, ro=None, **kw):
    """His outline gets to the mango first; the red and the yellow are still on their way."""
    h, sc = LW * H / W, 1080 * Q / LW; L = Label(sc, LW, h); rays(L, 500, 520, (0, 0, .3), WH, 22, (0, 0, LW, h)); L.rect(0, 0, LW, 176, RE); L.rect(0, h - 150, LW, 150, RE); [L.line([(-9, y), (350, y), (709, y)], [9, 9, 9]) for y in (176, h - 150)]
    L.word("आम छाप", 350, 98, 112, YE, edge=5); L.word("SAFETY MATCHES", 350, h - 92, 44, WH, font="slab", spread=5)
    with L.at(474, 452, 6, .74): mango(L)
    T = Label(sc, LW, h); T.rect(0, 0, LW, h, BL)
    with T.at(*at, -26, .66): leap(T, **{"look": (1, -.35), **kw})
    y, r, b, k = L.amounts(); ty, tr, tb, tk = T.amounts(); m = ((tb < .5) | (tk > .5)).astype(np.float32); k = k * (1 - m); y, r, b = (q * (1 - m) for q in (y, r, b))
    mv = lambda a, dx, dy: nshift(a, (dy * sc, dx * sc), order=0); y = np.maximum(y, mv(ty * m, *(yo or (-112 * lag, 104 * lag)))); r = np.maximum(r, mv(tr * m, *(ro or (-54 * lag, 50 * lag)))); k = np.maximum(k, tk)
    im = print_(L, SETS["aam"], 5, amounts=(y, r, b, k), wear=.8)[:H * Q, :W * Q]; im = np.pad(im, ((0, H * Q - im.shape[0]), (0, W * Q - im.shape[1]), (0, 0)), mode="edge")
    return im
