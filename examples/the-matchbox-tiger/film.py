"""The Matchbox Tiger: he smells a mango on another label, and climbs through all of them to get it. 33 s, printed in four inks. Every time comes from score.CUE."""
import functools
import math
import cairo
import numpy as np
from scipy.ndimage import gaussian_filter
from chalkshorts.litho import PrintFilm
from score import CUE as C, END, score
from shelf import *

FPS = 12
sin, pi = math.sin, math.pi

def ease(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def key(t, *ks, f=ease):
    """Value at t through (time, value) keys, eased between each pair; values may be numbers or nested lists."""
    if t <= ks[0][0]: return np.array(ks[0][1], float) if not np.isscalar(ks[0][1]) else ks[0][1]
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t < b: x = f((t - a) / (b - a)); u, v = np.array(u, float), np.array(v, float); r = u + (v - u) * x; return float(r) if r.ndim == 0 else r
    return np.array(ks[-1][1], float) if not np.isscalar(ks[-1][1]) else ks[-1][1]
lin = lambda x: min(1., max(0., x)); out = lambda x: 1 - (1 - lin(x)) ** 3; into = lambda x: lin(x) ** 2.4
def boing(t, a, amp=.12, f=4., d=.22): return 0. if t < a else amp * math.exp(-(t - a) / d) * math.cos(2 * pi * f * (t - a))
def held(t, *ks):                                                                          # no in-between: the last (time, value) passed
    r = ks[0][1]
    for a, v in ks: r = v if t >= a - 1e-6 else r
    return r
rnd = lambda t, k=0: np.random.default_rng(int(round(t * FPS)) * 31 + k).random
def squash(L, q, y=850, x=350):
    class G:
        def __enter__(g): g.a = L.at(x, y, 0, 1 - q, (1 + q) / (1 - q)); g.a.__enter__(); g.b = L.at(-x, -y); g.b.__enter__()
        def __exit__(g, *e): g.b.__exit__(); g.a.__exit__()
    return G()

# ---------- the shelf, with everything that stands still drawn once per shot ----------
@functools.lru_cache(3)
def still(cam, moving, skip, rest):
    cx, cy, z = cam; S = Scene(wall(23))
    for y in YS: Y = (y - cy) * z + H / 2; -200 < Y < H + 200 and plank(S, Y, y, 60 * z ** .6, 34 * z ** .6)
    for n in PLACE: n not in moving + skip and stand(S, cam, n, dict(rest).get(n, ()) and dict(dict(rest)[n]))
    return S.im
def stand(S, cam, n, o, dx=0, dy=0, rot=0):
    cx, cy, z = cam; c, r = PLACE[n]; x, y, w = (XS[c] - cx) * z + W / 2, (YS[r] - cy) * z + H / 2, WD * z
    if x > W or x + w * 1.12 < 0 or y < 0 or y - w * 1.5 > H: return
    box(S, face(n, max(1., w / LW * 1.25), o or {}), x + dx, y + dy, w, TURN[n] + rot)
def view(cam, faces, skip=(), rest=(), lit=(594, 768), after=None):
    S = Scene(still(cam, tuple(faces), skip, rest).copy()); [stand(S, cam, n, o) for n, o in faces.items()]
    after and after(S, lambda x, y: ((x - cam[0]) * cam[2] + W / 2, (y - cam[1]) * cam[2] + H / 2)); return light(S.im, *lit, 1500)
close = lambda n, z=2.5, dx=6, dy=-6: (centre(n)[0] + dx, centre(n)[1] + dy, z)
HOLE = (("bagh", (("gone", True),)),)

# ---------- the shots ----------
def f1(t):
    q = .03 * sin(2 * pi * t / .5) * (t < 1) + boing(t, 1, -.05) + .012 * sin(2 * pi * t * 2) * (t > 1.5); tilt = key(t, (0, 0), (.95, 0), (1.17, -7), (1.45, -5), (1.67, 9), (2.5, 12)) + (2.2 * sin(2 * pi * 6 * t) if 1 <= t < 1.5 else 0)
    m = "shut" if t < 1.5 else ("lick" if int((t - 1.5) * FPS) % 6 < 4 else "smile"); return view((centre("bagh")[0] + 24, centre("bagh")[1] - 38, 2.12), dict(bagh=dict(look=(0, 0) if t < 1 else (.85, -.75), mouth=m, tilt=tilt, sq=q, wag=.7 * sin(2 * pi * t), eyes="happy" if .58 <= t < .75 else "open")), lit=(430, 500))
@functools.lru_cache(1)
def beam(): yy, xx = np.mgrid[0:H * Q, 0:W * Q] / Q; return np.exp(-(np.hypot(xx - 775, yy - 375) / 330) ** 2)[..., None].astype(np.float32)
def f2(t):
    g = key(t, (2.95, 0), (3.12, 1)); p = 1 + .05 * g * sin(2 * pi * (t - 3)) + boing(t, 3, .12)
    def art(L):
        if g > .5:
            for i in range(12): a = i * pi / 6 + (t - 3) * .5; r = 262 + 10 * (int(t * 6 + i) % 2); L.line([(346 + r * math.cos(a), 552 + r * math.sin(a)), (346 + (r + 26) * math.cos(a), 552 + (r + 26) * math.sin(a))], [11, 3])
        with L.at(346, 556, -6 + 5 * g * sin(2 * pi * (t - 3) / 1.), 1.0 * p): mango(L)
    im = view((540, 960, 1), dict(aam=dict(art=art), bagh=dict(look=(.85, -.75), mouth="lick" if int(t * 6) % 4 else "smile", tilt=10 + 2 * sin(2 * pi * t), wag=sin(2 * pi * t))), lit=(790, 330)); return im * (1 - g + g * (.60 + .64 * beam()))
def f3(t):
    e = key(t, (4.5, -640), (4.83, -400), (5.08, -360), (5.33, -30), (5.7, 20), (6.0, 30), (6.5, 150)); w = sin(2 * pi * 2 * t); o = put(lambda L: leap(L, (1, -.5), "smile" if t > 5.25 else "shut", nod=-6 + 5 * sin(2 * pi * 2 * t), hind=.6 * w, fore=.5 * sin(2 * pi * 2 * t + 1.5), wag=w), 0, 0)
    g = lambda x: put(lambda L: o(L), x + e, 770 + 6 * abs(w), s=.8); tr = [(350, 604), (356, 680), (420, 730), (500, 700), (520, 620 - 20 * (t > 5.25)), (480, 570 - 36 * (t > 5.25))]
    return view((556, 1270, 1.2), dict(bagh=dict(gone=True, over=g(700)), hathi=dict(over=g(0), look=(-.6, .45) if t > 5.25 else (0, 0), eyes="shock" if t > 5.25 else "open", trunk=tr)), lit=(540, 900))
TIP = [(350, 604), (344, 700), (290, 764), (216, 730), (190, 630), (128, 556)]
def f4(t):
    on = t >= C["spray"]; r = rnd(t); a = t - C["spray"]; j = 5 * (r() - .5) if on else 0; w = sin(2 * pi * 2.6 * (t - 6.5)); suck = key(t, (6.95, 0), (7.17, 1), (7.25, -.6), (7.5, 0))
    tr = [(x + (12 * suck * (i > 2)), y + 26 * suck * (i > 2) + (3 * (r() - .5) if on else 0)) for i, (x, y) in enumerate(TIP)]
    def body(L):
        with L.at(236, 176, 0, .8): elephant(L, (-.9, .1), tr, "half" if t > 6.75 else "open")
    if not on:
        hi = lambda L: pose(L, [[(-70, -290), (-150, -330), (-176 + 26 * w, -420)], [(70, -290), (140, -230), (120, -160)]], [[(-52, -110), (-66, -60), (-72, -14)], [(52, -110), (66, -60), (72, -14)]], (-.8, 0), "smile" if t < 7.08 else "shut", "open" if t < 7.08 else "shock", 6 + 3 * w)
        return view(close("hathi"), dict(hathi=dict(body=body, over=put(hi, 196, 812, 0, .74, -1))), rest=HOLE)
    f = sin(2 * pi * 3 * t) * 14; wet = put(lambda L: pose(L, [[(-70, -290), (-150, -250 + f), (-176, -170 + 2 * f)], [(70, -290), (150, -250 - f), (176, -170 - 2 * f)]], [[(-52, -110), (-66, -60), (-72, -14)], [(52, -110), (66, -60), (72, -14)]], (0, 0), "shut", "tight", 9 + 3 * (r() - .5)), 196 - 14 * out(a / .3) + j, 812, 0, .74, -1)
    def jet(L):
        k = key(t, (7.25, .7), (7.33, 1.15), (7.5, 1), (8.3, 1), (8.5, .5)); s = 84 * k * (.9 + .25 * r()); x, y = 268 + j, 546
        L.shape(ribbon(opened([(334, 612), (306, 586), (284, 566)]), [34, 52, 74 * k]), WH, 8, False); [L.line([(328 + d, 606 - d), (290 + d * 1.6, 566 - d * 1.6)], [4, 9], BLUE) for d in (-10, 8)]; burst(L, x, y, s, WH, 11, .6, r() * 6); q = r() * 6; [L.line([(x + s * .3 * math.cos(b), y + s * .24 * math.sin(b)), (x + s * .6 * math.cos(b), y + s * .48 * math.sin(b))], [3, 10], BLUE) for b in np.linspace(q, q + 6.28, 8)[:-1]]
        R = np.random.default_rng(4).random; dr = []
        for i in range(16):                                                                # drops: each thrown up, then falling, again and again
            u = (a + .5 * R()) / .5; u = (u % 1) * .5 if a > .08 * (i % 4) else None; vx, vy, sz = -620 + 1150 * R(), -380 - 720 * R(), 9 + 10 * R()
            if u is not None: dr.append((x - 20 + vx * u, y - 20 + vy * u + 1500 * u * u, sz, math.degrees(math.atan2(vx, 900))))
        drops(L, [d for d in dr if d[1] < 840 and 74 < d[0] < 620])
    def run(L):
        A = loose(L, wet, run=key(t, (7.33, 0), (8.5, 330), f=lin)); K = Label(L.S); K.rect(0, 0, LW, LH, (1, 1, 0)); jet(K); y, r_, b, k = K.amounts(); m = ((y < .5) | (r_ < .5) | (k > .5)).astype(np.float32); return tuple(p * (1 - m) + q * m for p, q in zip(A, (y, r_, b, k)))
    return view(close("hathi"), dict(hathi=dict(body=body, amounts=run)), rest=HOLE)
def f5(t):
    e = key(t, (8.5, 470), (8.75, 330), (9.25, 60), (9.6, -60), (10, -420), f=lin); r = rnd(t); w = sin(2 * pi * 3 * t); up = lambda y: put(lambda L: leap(L, (.9, -.5), "wide", "shock", 74 + 6 * w, hind=w, fore=.7 * sin(2 * pi * 3 * t + 2), wag=w), 350 + 8 * (r() - .5), y, -90, .92); B = 392 + e * .3
    def low(L):
        L.shape(ribbon(opened([(214, 318), (270, 330 + e * .1), (340, B - 20)]), [36, 60, 120]), WH, 9, False); s = 128 * (.9 + .25 * r()); burst(L, 350, B, s, WH, 12, .62, r() * 6); q = r() * 6; [L.line([(350 + s * .27 * math.cos(a), B + s * .22 * math.sin(a)), (350 + s * .66 * math.cos(a), B + s * .52 * math.sin(a))], [3, 11], BLUE) for a in np.linspace(q, q + 6.28, 11)[:-1]]; up(-10 + e)(L)
        drops(L, [(350 + s_ * (90 + 260 * u), B - 60 - 420 * u + 760 * u * u, 20, s_ * 50) for i in range(6) for s_ in (-1, 1) for u in [((t * 1.9 + i / 6) % 1)] if 80 < 350 + s_ * (90 + 260 * u) < 620])
    return view((768, 1262, 2.02), dict(hathi=dict(over=low, look=(0, -.4), trunk=[(350, 604), (340, 700), (240, 740), (132, 670), (112, 500), (150, 350), (206, 316)], eyes="half"), rail=dict(over=up(990 + e), eyes=None)), lit=(540, 760), rest=HOLE)
def f6(t):
    s_ = key(t, (10, .56), (10.75, .72), (11.25, .98), (12, 1.35), (12.5, 2.05), f=lin); go_ = t - 10; k = lin((s_ - .56) / 1.5); tk = int(round(t * FPS)); rat = (tk % 2 - .5) * (2 + 7 * k) if t > 10.5 else 0
    xf = (350 * (1 - s_) - 40 - 34 * k, 830 * (1 - s_) + 190 * k ** 2 + rat, (tk % 3 - 1) * .5 * k, s_); run_ = t >= C["whistle"]; a = sin(2 * pi * 3 * t); q = boing(t, 10, .24, 3.2, .16)
    def who(L):
        if run_:
            u = max(0, a) * 46; v = max(0, -a) * 46; f = 24 * a
            pose(L, [[(-70, -290), (-170, -330 + f), (-206 + f, -430 + f)], [(70, -290), (170, -320 - f), (214 + f, -400 - f)]], [[(-52, -110), (-84, -64 - u * .6), (-70, 0 - u)], [(52, -110), (84, -64 - v * .6), (70, 0 - v)]], (-.3, -.9) if t < 11.7 else (0, .3), "wide", "shock", 7 * a, tl=[(70, -120), (160, -60 + f), (240, -110 - f), (250, -200), (300, -230 + f)])
        else:
            b = t >= 10.67; pose(L, [[(-70, -290), (-140, -230), (-128, -150)], [(70, -290), (140, -230), (128, -150)]] if t > 10.33 else [[(-70, -290), (-170, -300), (-210, -360)], [(70, -290), (170, -300), (210, -360)]], [[(-52, -110), (-60, -60), (-62, -14)], [(52, -110), (60, -60), (62, -14)]], held(t, (10, (0, 0)), (10.67, (-1, 0)), (10.92, (.9, 0)), (11.08, (-1, -.6))), "shut" if b else "smile", held(t, (10, "tight"), (10.25, "happy"), (10.67, "open"), (11.08, "shock")), -6 if b else 5)
    def go(L):
        with L.at(470 - 16 * k + (4 * a if run_ else 0), 868, 0, .62 * (1 - q), (1 + q) / (1 - q)): who(L)
        if 11.25 <= t < 11.92: z = 1 + .1 * (tk % 2); L.word("छुक छुक!", 236, 262 + 5 * (tk % 2), 74 * z, RE, edge=7)
        if t < 10.25:
            for s in (-1, 1): [L.shape(ell(470 + s * (110 + 190 * go_ + 34 * i), 858 - 16 * i, 24 - 5 * i - 30 * go_), WH, 6) for i in range(2)]
    return view(close("rail"), dict(rail=dict(xf=xf, eyes=None if t < 10.25 else (.6, .2 + .7 * k), over=go)), rest=HOLE)
def f7(t):
    e = key(t, (12.5, 470), (12.92, 60), (13.5, -90), (14, -400), f=lin); w = sin(2 * pi * 1.4 * t); y = 650 - 60 * sin(pi * lin((t - 12.5) / 1.5)); g = lambda x: put(lambda L: leap(L, (.9, .1), "wide" if t < 13.2 else "smile", "shock" if t < 13.2 else "happy", hind=.7 * w, fore=.6 * sin(2 * pi * 1.4 * t + 1), wag=w), x + e, y, sx=-1)
    return view((540, 990, 1.12), dict(rail=dict(over=g(0), eyes=(-.8, .2)), chand=dict(over=g(700), awake=False)), lit=(540, 800), rest=HOLE)
LA, LB = [[(-44, -112), (-50, -62), (-40, -16)], [(46, -122), (132, -146), (146, -74)]], [[(-46, -122), (-20, -146), (30, -86)], [(44, -112), (56, -62), (66, -16)]]
def f8(t):
    hit = t >= C["star"]; s = (t - 14) / .5; x0 = key(t, (14, 128), (14.5, 168), (15, 208), (15.5, 244), (15.75, 262)); ph = .5 - .5 * math.cos(pi * s); y0 = 768 - 12 * abs(sin(pi * s)) * (not hit); q = boing(t, 15.75, .10, 5)
    legs = LA if hit else [[tuple(np.array(a) * (1 - ph) + np.array(b) * ph) for a, b in zip(u, v)] for u, v in zip(LA, LB)]; d = 8 * sin(2 * pi * t)
    paws = [[(-70, -290), (-160, -310), (-196, -390)], [(70, -290), (160, -310), (196, -390)]] if hit else [[(-70, -290), (-30, -232 + d), (60, -262 + d)], [(70, -290), (128, -238 - d), (166, -290 - d)]]
    tip = lambda L: pose(L, paws, legs, (0, .9) if 15.75 <= t < 16.08 else (.95, -.7), "wide" if hit else "shut", "shock" if hit else "open", 0 if hit else -9 + 16 * ph, tl=[(-70, -120), (-150, -96), (-196, -150 + d), (-190 - d, -226), (-232 - d, -262)])
    def go(L):
        if hit: z = 1 + boing(t, 15.75, .5, 3, .12); burst(L, x0 + 106, y0 - 30, 78 * z, YE, 10, .55, (t - 15.75) * 3); star(L, x0 + 106, y0 - 30, 30, WH, 5, .45, 6)
        with L.at(x0, y0, 0, .72 * (1 - q), (1 + q) / (1 - q)): tip(L)
        if hit: L.word("टन!", 500, 700, 120 * (1 + boing(t, 15.75, .3, 3, .12)), YE, edge=8)
        else: z = 1 + .16 * sin(2 * pi * (t - 14.05) / 1.5); L.word("ख़र्र...", 512, 690 - 14 * z, 66 * z, YE, edge=6)
    return view(close("chand"), dict(chand=dict(awake=False, over=go)), rest=HOLE)
def f9(t):
    look = held(t, (16.5, (0, 0)), (17.25, (.95, -.4)), (17.5, (0, 0)), (17.75, (.95, -.4)), (18, (0, 0))); q = 0 if t < 18 else .05 * sin(pi * lin((t - 18) / .4)); a = t - 17
    def go(L):
        with L.at(206, 822, 0, .74 * (1 - q), (1 + q) / (1 - q)): sit(L, look, "shut" if t < 17.25 else "smile", 0 if t < 18 else 4, "happy" if t >= 18 else "open", wag=0 if t < 18 else sin(2 * pi * 2 * t))
        if 17 <= t < 18: drops(L, [(96 - 8 * a, 400 + 150 * a, 19, 0)] + ([(330 + 4 * a, 440 + 130 * (a - .4), 15, 0)] if a > .4 else []))
    return view(close("chand", 3., -10, 14), dict(chand=dict(over=go, awake=t < 18)), rest=HOLE)
def f10(t):
    x, y = key(t, (18.5, (70, 1010)), (19.4, (226, 716)), (20.4, (238, 700)), (20.58, (228, 716)), (21, (600, 250))); bl = t >= C["burst"]; w = sin(2 * pi * (2 if t < 19.5 else 1.2 if not bl else 4) * t); fx = key(t, (18.5, (310, 20)), (19.4, (286, 30)), (20.4, (276, 26)), (20.7, (330, 70)))
    def go(L):
        for i in range(6): u = (t * .55 + i / 6) % 1; L.shape(ell(330 + 16 * sin(9 * u + i) + 18 * (i % 3), 470 - 230 * u, 8 + 9 * u), WH, 6)
        swell_ = key(t, (19.5, 1), (20.45, 1.12)); put(lambda L: leap(L, (1, -.25), "wide" if bl else "puff", "shock" if t > 19.5 else "open", 30 + 3 * w, hind=w, fore=.7 * sin(2 * pi * 2 * t + 1), wag=w), x, y + 6 * w * (not bl), -34, .58 * swell_)(L)
        if bl:
            a = t - 20.5
            for i in range(9): u = max(0, a - .03 * i); u > 0 and L.shape(ell(248 + 60 * sin(i * 2.4) + 20 * sin(8 * u + i), 560 - (520 + 40 * i) * u, 16 + (i * 7 % 5) * 7), WH, 7)
    return view(close("machhli"), dict(machhli=dict(xf=(*fx, 2 * sin(2 * pi * .5 * t), .66), look=(-16, held(t, (18.5, 20), (19.4, 14), (20.5, 6))), over=go)), rest=HOLE)
AIR = ((21, (-300, 1190)), (21.42, (40, 1040)), (21.75, (64, 1028)), (22.17, (196, 955)), (22.5, (212, 946)), (22.92, (330, 868)), (23.5, (336, 864)))
def f11(t):
    p = lambda s: np.array(key(s, *AIR, f=out)); a, b, c = p(t), p(t - .30), p(t - .15); w = sin(2 * pi * (t - 21) / .75 * 1.0)
    return leap_still(at=tuple(a), yo=tuple(b - a + (-14, 10)), ro=tuple(c - a + (8, -6)), hind=w, fore=sin(2 * pi * (t - 21) / .375) * .8, wag=w, mouth="smile" if t < 22.5 else "wide", look=(1, -.5))
def f12(t):
    q = boing(t, 23, .16, 3.4, .15) + boing(t, 23.5, -.05, 5, .1) + boing(t, 24, -.07, 5, .12); n = 3.2 * sin(2 * pi * (t - 24)) * (t >= 24)
    yo, ro = key(t, (23.33, (-520, 40)), (23.5, (-13, 9)), f=into), key(t, (23.83, (520, -40)), (24, (10, -8)), f=into)
    def body(L):
        with squash(L, q): hug(L, eyes="happy", mouth="smile", nod=n, bob=2 * abs(n) / 3)
    def hearts(L):
        for i, (x, y, r, a, s) in enumerate(((112, 262, .9, -14, 24.08), (440, 286, 1.25, 12, 24.17), (572, 350, .85, 20, 24.33), (560, 470, .7, -8, 24.58))):
            if t >= s:
                with L.at(x + 6 * sin(5 * t + i), y - 30 * (t - s), a, r * (1 + boing(t, s, .5, 3, .12))): L.shape([(0, 26), (-30, -4), (-26, -28), (-8, -28), (0, -14), (8, -28), (26, -28), (30, -4)], RE, 7)
    on = lambda s: 1. if t >= s - 1e-6 else 0.
    return view(close("aam"), dict(aam=dict(art=hearts, amounts=lambda L: loose(L, body, tuple(yo), tuple(ro), ink=(on(23.33), on(23.83), on(23.83))))), rest=HOLE)
def hand_shot(t):
    bx, by, rot = key(t, (25.83, (0, 0, 0)), (26.08, (-46, -118, 4.5)), (26.25, (-40, -110, 4)), (26.75, (980, -40, 15))); hx = key(t, (25, 640), (25.5, 190), (25.62, 200), (25.75, 0)); got = t >= C["grab"]
    def after(S, to):
        x0, y0 = to(XS[1], YS[0]); w = WD * 1.5; x, y = x0 + bx, y0 + by
        if t > 25.83: S.shade(S.layer(lambda c: poly(c, [(x0, y0), (x0 + w, y0), (x0 + w * 1.11, y0 - w * .06), (x0 + w * .11, y0 - w * .06)], "#000000")), 3, 0, 0, .28)
        if t >= 26.75: return
        a = face("aam", w / LW * 1.25, dict(art=lambda L: hug(L, eyes="shock" if t > 25.5 else "open", mouth="wide" if got else "shut", look=(.6, .9) if got else (1, .5) if t > 25.17 else (0, 0), nod=3 * sin(2 * pi * 4 * t) * got)))
        b, th = (S.layer(f) for f in fingers(x + w * 1.05 + hx, y - 250 + hx * .35)); S.shade(b, 22, 26, 30, .5); S.over(b); box(S, a, x, y, w, TURN["aam"] + rot); hx > 30 and S.shade(th, 14, -18, 22, .4); S.over(th)
    return view((700, 460, 1.5), {}, ("aam",), HOLE, (700, 700), after)
def fingers(hx, hy):
    def ink(c, p, col, lw=8): c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*rgb(LN)); c.stroke()
    o = lambda pts: [(hx + a, hy + b) for a, b in pts]
    def back(c): ink(c, closed(o([(-70, -150), (60, -170), (170, -60), (330, 170), (420, 420), (120, 420), (40, 190), (-70, 120)])), SKIN)
    def thumb(c):
        ink(c, closed(o([(150, 40), (40, 24), (-70, 10), (-150, 18), (-178, 52), (-150, 88), (-60, 104), (20, 150), (90, 250), (220, 260), (240, 130)])), SKIN); poly(c, o([(110, 30), (200, 90), (250, 200), (200, 270), (100, 255), (70, 190)]), SKIN)
        ink(c, closed(o([(-172, 50), (-150, 26), (-108, 28), (-98, 52), (-112, 74), (-152, 78)])), "#E3B08C", 5); [(c.move_to(hx - 18 + d, hy + 32), c.curve_to(hx - 8 + d, hy + 48, hx - 8 + d, hy + 66, hx - 20 + d, hy + 84), c.set_line_width(4), c.set_source_rgb(*rgb(SKD)), c.stroke()) for d in (0, 16)]
        ink(c, o([(96, 330), (390, 210), (1100, 1500), (520, 1700)]), "#F0E9DA", 9); ink(c, o([(80, 318), (384, 194), (414, 262), (112, 392)]), "#FFFDF5", 9)
        for i in range(1, 6): c.move_to(hx + 112 + i * 48, hy + 392 - i * 22); c.line_to(hx + 440 + i * 92, hy + 1640 - i * 30); c.set_line_width(5); c.set_source_rgb(*rgb("#7FA3B8")); c.stroke()
    return back, thumb
def f14(t):
    go = t >= 28; dx = key(t, (28, 0), (28.42, 1), f=ease); tr = [(350, 604), (352, 690), (330, 770), (258, 800), (206 - 10 * sin(2 * pi * t), 762), (214 - 24 * sin(2 * pi * t), 706 - 30 * (t > 28.5))]; look = held(t, (27.5, (-1, 0)), (27.75, (1, 0)), (28, (-1, 0)), (28.5, (0, 0)), (28.92, (.75, 0)), (29.25, (0, 0))); q = boing(t, 28.42, .08) + boing(t, 28.5, .05)
    el = lambda x, y, s: put(lambda L: elephant(L, look, tr, "half" if t > 28.92 else "open", tache=t >= C["tache"]), x, y, 0, s)
    def bagh_(L):
        if go: clipbox(L, lambda: put(el(0, 0, 1), 30 + 760 * (1 - dx), 8 + 672 * q, 0, .96 * (1 - q))(L))
        if 28.5 <= t < 28.75: [L.line([(350 + s * (210 + 14 * i), 600 + 34 * (i - 1)), (350 + s * (250 + 14 * i), 590 + 50 * (i - 1))], [9, 3]) for s in (-1, 1) for i in range(3)]
    ha = dict(gone=True, over=lambda L: dx < 1 and clipbox(L, lambda: el(-720 * dx, 0, 1)(L))) if go else dict(look=look, trunk=tr)
    return view((556, 1270, 1.2), dict(bagh=dict(gone=True, over=bagh_), hathi=ha), skip=("aam",), lit=(300, 900))
@functools.lru_cache(1)
def shirt():
    y, x = np.mgrid[0:H * Q, 0:W * Q].astype(np.float32) / Q; im = np.ones((H * Q, W * Q, 3), np.float32) * np.array(rgb("#E9DFCB"), np.float32); st = lambda u, p, w: ((u % p) < w).astype(np.float32)[..., None]; v = x + 12 * np.sin(y / 260)
    for u, p, w, c, k in ((v, 150, 46, "#3E6E8E", .6), (y, 150, 46, "#3E6E8E", .6), (v - 88, 150, 10, "#C1452F", .75), (y - 88, 150, 10, "#C1452F", .75)): im *= 1 - st(u, p, w) * k * (1 - np.array(rgb(c), np.float32))
    im *= (1 + .035 * (noise((.6, 2.2), 5) + noise((2.2, .6), 6)) + .05 * noise((90, 50), 7))[..., None]; P = [(120, 1236), (930, 1236), (930, 1800), (525, 1920), (120, 1800)]; S = Scene(im)
    def seams(c):
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(7); c.set_source_rgba(.1, .12, .18, .6); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.stroke(); c.set_dash([18, 12]); c.set_line_width(4.5); c.set_source_rgb(*rgb("#FBF6EA")); q = [(138, 1256), (912, 1256), (912, 1788), (525, 1898), (138, 1788)]; c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path(); c.stroke(); c.move_to(138, 1316); c.line_to(912, 1316); c.stroke()
    m = S.layer(lambda c: poly(c, P, "#FFFFFF")); return im, m, np.roll(im, (38 * Q, 52 * Q), (0, 1)) * 1.05, S.layer(seams)
def f15(t):
    im, m, pk, seams = shirt(); S = Scene(im.copy()); step = sin(2 * pi * t); tk = int(round(t * FPS)); n = 0 if t < C["bite"] else 1 if t < C["again"] else 2
    ch = lambda a: "chew" if int((t - a) * FPS) // 2 % 2 == 0 else "shut"
    eyes, mouth, look = held(t, (29.5, ("happy", "smile", (0, 0))), (29.92, ("happy", "wide", (0, 0))), (30.25, ("tight", ch(30.25), (0, 0))), (30.42, ("happy", ch(30.25), (0, 0))), (30.67, ("open", ch(30.25), (0, 0))), (30.83, ("open", "shut", (0, .1))), (31, ("half", "wide", (0, .15))), (31.08, ("half", "smile", (0, .15))), (31.5, ("half", "wide", (0, .15))), (31.75, ("half", "chew", (0, .15))), (32, ("half", "shut", (1, .8))), (32.25, ("half", "wide", (1, .8))), (32.375, ("half", ch(32.375), (0, .1))))
    dip = key(t, (29.9, 0), (30.17, 1), (30.25, 1), (30.42, 0), (32.1, 0), (32.33, 1), (32.42, 1), (32.6, 0))
    def art(L):
        hug(L, eyes=eyes, mouth=mouth, bite=n, look=look, nod=14 * dip + 2 * step * (t < 30.8), bob=30 * dip)
        for a0 in (C["bite"], C["again"]):
            u = t - a0
            if 0 <= u < .5: R = np.random.default_rng(3).random; [L.flat([(x + 9 * math.cos(b), y + 9 * math.sin(b)) for b in (h, h + 2.2, h + 4)], WH) or L.outline(np.array([(x + 9 * math.cos(b), y + 9 * math.sin(b)) for b in (h, h + 2.2, h + 4)]), 4) for i in range(8) for h in [R() * 6 + 9 * u] for x, y in [(330 + (R() - .4) * 520 * u, 560 - 260 * R() * u + 900 * u * u)]]
        if t >= C["paper"]: L.word("काग़ज़...", 516, 296, 72 * (1 + boing(t, 31, .3, 3, .12)), WH, edge=6)
    box(S, face("aam", 1.2, dict(art=art)), 190 + 5 * step, 1410 + 12 * abs(sin(pi * t)), 650, -5 + 1.1 * step); a = m[..., 3:]; S.shade(m, 14, 0, -10, .55); S.im = S.im * (1 - a) + pk * a; S.over(seams); return light(S.im, 540, 700, 1500)


SHOTS = [(0, f1), (2.5, f2), (4.5, f3), (6.5, f4), (8.5, f5), (10, f6), (12.5, f7), (14, f8), (16.5, f9), (18.5, f10), (21, f11), (23, f12), (25, hand_shot), (27.5, f14), (29.5, f15)]

PUSH = [(0, 1.0, 1.05), (2.5, 1.0, 1.0), (3, 1., 1.05), (4.5, 1, 1), (6.5, 1, 1.03), (8.5, 1, 1), (10, 1., 1.03), (11.25, 1.03, 1.10), (12.5, 1, 1), (14, 1, 1.03), (16.5, 1.0, 1.06), (18.5, 1, 1.02), (21, 1., 1.05), (23, 1.02, 1.02), (25, 1, 1.), (27.5, 1, 1), (28.5, 1.0, 1.02), (29.5, 1, 1.05), (30.75, 1.05, 1.12), (33, 1.12, 1.12)]
KICK = [(7.25, 9), (10, 14), (11.25, 8), (15.75, 9), (23, 10), (23.5, 9), (24, 13), (25.75, 8), (28.5, 5), (30.25, 7), (32.375, 6)]
tremble = lambda t: (3 * (t - 11.25) / 1.25 if 11.25 <= t < 12.5 else 0) + (3 if 7.25 <= t < 9.6 else 0)

film = PrintFilm("the-matchbox-tiger", END, SHOTS, score, push=PUSH, kick=KICK, shiver=tremble, focus=lambda t: .42 if t >= 29.5 else .5)

if __name__ == "__main__":
    film.main()
