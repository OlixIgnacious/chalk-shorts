"""Sukoon: Mouse lives on a real desk and only wants a biscuit. 35.5 s. "Sukoon" is peace, and it is what the mug says.

The photograph and everything known about it are in scene.json; every time comes from score.CUE; every place is in the photo's own pixels.
"""
import math
from pathlib import Path
import cairo
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from score import CUE as C, LENGTH, score
from chalkshorts import H, W, arc, brush, cos, curve, ease, mix, pi, pop, ring, sin, toon, u
from chalkshorts import keys as keys_
from chalkshorts.cast import h_mouse
from chalkshorts.photo import PhotoFilm, Shot, oval
from chalkshorts.shapes import smooth

lean_in = lambda z, at: (z, *at)


# ---------- the photographs, each made ready once ----------
def focus(s):
    """Down at Mouse's height the far things go soft, and the names on the screen with them. The mug stays sharp."""
    a, x0 = s.scene.photo.copy(), int(s.v[0])
    b = np.s_[:, max(0, x0 - 60):x0 + 1080]
    p, (h, w) = a[b], a[b].shape[:2]
    m = np.zeros((h, w), np.float32)
    if x0 < 2000:
        f = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
        q = cairo.Context(f)
        q.translate(-max(0, x0 - 60), 0)
        for i, v in enumerate(smooth(s.scene.points("mug"))):
            (q.line_to if i else q.move_to)(*v)
        q.fill(), f.flush()
        m = np.ndarray((h, f.get_stride()), np.uint8, f.get_data())[:, :w].astype(np.float32) / 255
    keep = 1 - np.clip(gaussian_filter(m, 1.5) * 1.6, 0, 1)
    a1, a2 = (9, 4) if x0 < 2000 else (4.5, 2.5)
    far, mid = (gaussian_filter(p * keep[..., None], (r, r, 0)) / (gaussian_filter(keep, r)[..., None] + 1e-4) for r in (a1, a2))
    y = np.arange(h, dtype=np.float32)[:, None, None]
    lo, hi = (1640, 1500) if x0 < 2000 else (1545, 1470)
    t, k = np.clip((lo - y) / (lo - hi), 0, 1), np.clip((hi - y) / 260, 0, 1)
    g = t * keep[..., None]
    a[b] = p * (1 - g) + (mid * (1 - k) + far * k) * g
    s.im = s.sample(a)


def tea(s, dy=13):
    """The mug was empty. It is not any more."""
    focus(s)
    mouth, x = s.scene.points("mouth"), s.X
    s.opening = s.mask(mouth, .8)
    s.tea = s.mask([(a, b + dy) for a, b in mouth], .8) * s.opening
    t = np.clip((x - 830) / 240, 0, 1)[..., None]
    col = np.array([.70, .47, .29], np.float32) * (1 - t) + np.array([.60, .37, .21], np.float32) * t
    edge = np.clip(s.tea - s.mask([(950 + (a - 950) * .955, 1576 + (b - 1576) * .90 + dy) for a, b in mouth], 2.0), 0, 1)[..., None]
    col = col + s.grain[..., None] * .010
    col = col * (1 - edge * .5) + np.array([.84, .66, .47], np.float32) * edge * .5
    s.im = s.im * (1 - s.tea[..., None]) + col * s.tea[..., None]
    s.im = s.im * (1 - .30 * (gaussian_filter(np.clip(s.opening - s.tea, 0, 1), 5) * s.tea)[..., None])


def lit(s):
    """The keyboard's own lights, so that they can breathe."""
    focus(s)
    m = s.im.max(-1) - s.im.min(-1)
    s.lamp = (np.clip((m - .28) / .25, 0, 1) * ((s.Y > 1500) & (s.Y < 1780) & (s.im[..., 2] > s.im[..., 1] * 1.25)))[..., None].astype(np.float32)
    s.lamp = gaussian_filter(s.lamp, (2, 2, 0))


def two(s):
    s.crisp = s.im
    focus(s)


def drip(c, x, y, k, vx, vy):
    c.sweat(x, y, k, math.degrees(math.atan2(vx, -vy)))


# ---------- the story ----------
def peek(s):
    t = s.t
    s.steam(960, 1560, .34)
    behind = (1 - s.mask("mug")) * np.clip(1740 - s.Y, 0, 1)
    lean = ease(t, C["lean"] - .1, .3)
    if t < C["lean"] - .1:
        y = 1735 + 200 * (1 - ease(t, -.2, .45)) + 260 * ease(t, C["duck"], .2)
        s.toon(lambda c: toon(c, "mouse", 950, y, .80, eye="wide" if .45 < t else "pie", look=(keys_(t, (.6, -.4), (.75, -.4), (.9, .45)), .1), armless=True, sy=1 + .05 * ring(t, C["eyes"])), behind)
    else:
        go = ease(t, C["zip"], .25)
        back = arc(t, C["zip"] - .25, .3)
        x = mix(1010, 1092, lean) - 26 * back + 560 * go ** 1.6
        spot = t >= C["spot"]
        up = 16 * abs(ring(t, C["spot"], 2.6, 5)) if spot else 0
        if go:
            s.feet((x + 58, 1722, 40), keep=s.behind("mug"))
        else:
            s.dark(oval(1150, 1726, 60, 17), .34 * lean, 11, 1 - s.mask("mug")), s.dark(oval(1150, 1723, 40, 6.4), .62 * lean, 3, 1 - s.mask("mug"))
        s.toon(lambda c: toon(c, "mouse", x, 1722 - up, .80, rot=13 * lean + 12 * go - 10 * back, eye="wide" if spot and t < C["spot"] + .35 else "pie", look=(.42, .06), mouth="open" if spot else "smile", near=(-20, -120) if not go else (-120, -190, 20, "open"),
                              far=(20, -110) if not go else (150, -200, -20, "open"), feet=((74, 12, -10), (-20, 20, 0)) if not go else ((96, -20, -30), (-90, -30, 30)), head=(12, 0, -10), sx=1 + .22 * go, sy=(1 - .10 * go) * (1 + .06 * ring(t, C["spot"]) * spot)),
               behind if go < .02 else 1 - s.mask("mug") * (s.X < 1140))
        if lean > .6 and not go and back < .5:
            s.dark(oval(1106, 1648, 20, 16), .30, 6)
            def hand(c):
                with c.at(1112, 1640, .80):
                    c.mitt(0, 0, 1.05, 186, "grip", -1)
            s.toon(hand)
        s.dust(1230, 1722, C["zip"] + .08, keep=1 - s.mask("mug"))
    s.camera(*lean_in(mix(1.0, 1.05, ease(t, .2, 2.5)), (1040, 1650)))


def keys(s):
    t = s.t
    s.im *= 1 + s.lamp * (.16 * sin(3 * t) + .10)
    K_ = [(C["keys"] - .3, 2010), (C["step1"], 2160), (C["step2"], 2300), (C["clack"], 2440), (C["clack2"], 2560)]
    run, y0 = t >= C["run"], 1700
    if run:
        q = (t - C["run"]) / .11
        x, h = 2560 + 560 * u(t, C["run"], 1.05) ** 1.15, 26 * abs(sin(pi * q))
        a = pi * q
        feet = ((60 * cos(a), -30 * max(0, sin(a)), -20 * cos(a)), (-60 * cos(a), -30 * max(0, -sin(a)), 20 * cos(a)))
        k, since = 0, 9
    else:
        k = max(i for i, (a, _) in enumerate(K_) if t >= a - .26 or i == 0)
        a, x1 = K_[k]
        x0 = K_[k - 1][1] if k else x1
        g = ease(t, a - .25, .25) if k else 1
        x, h, since = mix(x0, x1, g), 46 * sin(pi * g) if g < 1 else 0, t - a
        feet = ((46, 0, 0), mix((-60, -20, 20), (-92, -50, 34), g))
    loud = C["clack"] <= t < C["clack2"] - .25
    soft = C["clack2"] <= t < C["run"]
    land = ring(t, K_[k][0], 3, 7) if not run and since >= 0 else 0
    for a, xk in K_[1:]:
        if t >= a:
            f = math.exp(-5 * (t - a))
            s.glow(xk + 40, 1716, 46, (.55, .22, .75), .9 * f)
    if run:
        s.glow(x + 40, 1716, 60, (.6, .2, .55), .6)
    s.feet((x + 42, y0 + 2, 38), lift=min(1, h / 50))
    lk = keys_(t, (C["clack"] + .3, -.45), (C["clack"] + .5, .45)) if loud else .3
    eye = "squeeze" if loud and since < .28 else "wide" if loud or run or soft else "pie"
    mouth = "teeth" if loud or run or soft else "flat"
    w = 8 * sin(9 * t)
    s.toon(lambda c: toon(c, "mouse", x, y0 - h, .84, rot=(5 if not run else 12) + (0 if loud else .4 * w), eye=eye, look=(lk, .05), mouth=mouth, near=(-150, -236 + w, 26, "open", 200) if not run else (-130, -200 - 3 * w, 26, "open", 200),
                          far=(176, -226 - w, -26, "open", -20), feet=feet, head=(0, 0, -6), sy=1 - .10 * land, sx=1 + .08 * land))
    s.say("CLACK!", 2460, 1240, 104, 20, -5, C["clack"], C["clack2"] - .1)
    s.say("CLACK", 2700, 1290, 42, 9, 4, C["clack2"], C["run"] - .1)
    for i in range(6):
        a = C["run"] + .11 * i
        s.say("CLACK!", 2200 + 92 * i, 1310 - 95 * (i * 2 % 5), 50, 11, (-9, 7, -4, 10, -7, 5)[i], a, C["shush"] + .1, seed=i)
    z = 1 + .02 * abs(land) * (3 if loud else 0)
    s.camera(*lean_in(z, (2460, 1500 + (9 * ring(t, C["clack"], 6, 7) if loud else 0))))


def shush(s):
    t = s.t
    x = keys_(t, (C["shush"] - .05, 2790), (C["reach"], 2985))
    walk = u(t, C["shush"], .5)
    st = 4 * pi * walk if 0 < walk < 1 else 0
    reach = ease(t, C["reach"], .2)
    seen, shh = t >= C["notice"], ease(t, C["shh"] - .12, .15) * (1 - ease(t, C["cousin"] - .3, .25))
    y = 1896 - (22 * abs(ring(t, C["notice"], 2.4, 7)) if seen else 0)
    feet = ((52 + 20 * cos(st) * (st > 0), -26 * max(0, sin(st)), 0), (-46 - 20 * cos(st) * (st > 0), 6 - 26 * max(0, -sin(st)), 0))
    s.feet((x - 34, 1902, 40), (x + 48, 1896, 40)), s.dark(oval(x - 10, 1914, 120, 26), .22, 20)
    if reach > .9:
        s.dark(oval(3122, 1738, 24, 14), .35, 6)
    near = mix((-60, -100), (66, -168), shh) + (mix(-34., 62., shh),) + (("point", mix(40, -86, shh)) if shh > .5 else ("grip", None))
    jab = 5 * sin(20 * t) * (C["shh"] <= t < C["hush"])
    near = (near[0], near[1] + jab) + near[2:]
    look = keys_(t, (C["notice"] - .05, (.42, -.05)), (C["notice"] + .05, (.40, .46)))
    lean = 5 * ease(t, C["hush"], .4) * (1 - ease(t, C["cousin"] - .2, .2))
    s.toon(lambda c: toon(c, "mouse", x, y, .82, rot=lean, eye=("flat" if t >= C["hush"] + .2 else "wide") if seen else "pie", look=look, mouth="o" if shh > .4 else "worry" if seen else "smile", near=near, far=mix((90, -120), (166, -200), reach) + (26, "grip", -12), feet=feet, head=(-6, -10, 4)))
    s.say("SHH!", 3095, 1472, 84, 17, -6, C["shh"], C["hush"] + .15)
    s.camera(*lean_in(mix(1., 1.12, ease(t, C["shh"], 1.5)), (3130, 1800)))


def cousin(s):
    t = s.t
    hug = ease(t, C["hug"] - .12, .2)
    step = ease(t, C["cousin"], .4)
    jump = 40 * arc(t, C["family"] - .02, .24) + 30 * arc(t, C["hug"] - .12, .2)
    x, y = mix(mix(2985, 3060, step), 3178, hug), mix(mix(1896, 1990, step), 2030, hug)
    s.feet((x - 34, y + 6, 40), (x + 48, y, 40), lift=min(1, jump / 60)), s.dark(oval(x - 6, y + 18, 120, 26), .22, 20)
    if hug > .9:
        s.dark(oval(3390, 1968, 26, 13), .4, 6)
    if t >= C["blink"]:
        g = max(arc(t, C["blink"] - .04, .3), arc(t, C["blink"] + .3, .3))
        s.glow(3440, 1862, 62, (.55, .95, .25), .9 * g)
    fam = t >= C["family"]
    look = keys_(t, (C["cousin"], (.40, .2)), (C["cousin"] + .15, (.30, -.45)), (C["tail"], (.30, -.45)), (C["tail"] + .12, (-.50, .30)), (C["family"] - .08, (-.50, .30)), (C["family"], (.45, -.1)))
    peep = C["blink"] <= t < C["blink"] + .5
    squeeze = .05 * sin(2 * pi * 2 * (t - C["hug"])) * (hug == 1)
    near = mix((-60, -100, -34.), (214, -150, 40.), hug) + ("open", 4 if hug > .5 else None)
    if not fam and t > C["tail"]:
        near = mix((-60, -100, -34.), (-128, -96, -20.), ease(t, C["tail"], .15)) + ("grip", None)      # his own, to compare
    s.toon(lambda c: toon(c, "mouse", x, y - jump, .82, rot=17 * hug, eye="wide" if fam and hug < .5 else "pie" if peep or hug < .5 else "shut", look=look if hug < .5 else (.45, .1), mouth="open" if fam and hug < .5 else "smile" if fam else "flat", near=near,
                          far=mix((90, -110), (120, -120), hug) + (10, "grip"), feet=mix(((52, 0, 0), (-46, 6, 0)), ((40, 14, -16), (-58, -10, -16)), hug), head=mix((0, 0, 0), (22, 14, 6), hug), sx=1 + squeeze, sy=1 - squeeze))
    for i, (a, dx, k) in enumerate(((C["hug"] + .15, 0, 1.), (C["hug"] + .65, -52, .6), (C["hug"] + 1.0, 46, .7))):
        if t >= a:
            q = (t - a) / 1.7
            def heart(c, k=k * pop(t, a, .3) * (1 + .07 * sin(4 * pi * (t - a))), dx=dx, q=q, i=i):
                with c.at(3030 + dx + 14 * sin(4 * t + i), 1650 - 170 * q, k):
                    c.blob([(0, 0), (-22, -37), (-52, -39), (-62, -11), (-42, 25), (0, 61), (42, 25), (62, -11), (52, -39), (22, -37)], .97, 7)
            s.toon(heart, tint=(.95, .30, .26), a=1 - ease(t, a + 1.3, .4))
    s.camera(*lean_in(mix(1.12, 1.0, ease(t, C["cousin"], .4)) + .10 * hug, (3230, 1850)))


def turn_face(s, q):
    """The smiley goes round inside its frame, like a coin."""
    if q <= 0:
        return
    x, y, k = s.v
    cx, cy = 3365, 1268
    c = max(.04, abs(cos(pi * q)))
    b, full = s.patch(oval(cx, cy, 64, 54), 1.2)
    m = np.clip((1 - np.hypot((s.X[b] - cx) / (64 * c), (s.Y[b] - cy) / 54)) * 40 * c + .5, 0, 1)
    if q < .5:
        src = [((s.Y[b] - y) * k - .5), (((cx + (s.X[b] - cx) / c) - x) * k - .5)]
        face = np.stack([map_coordinates(s.im[..., i], src, order=1, mode="nearest") for i in range(3)], -1)
    else:
        face = (.80 + .05 * np.clip((s.X[b] - 3300) / 130, 0, 1) - .05 * np.clip((s.Y[b] - 1215) / 105, 0, 1))[..., None] * np.array([1.0, .955, .915], np.float32) + s.grain[b][..., None] * .012
        d = np.hypot((s.X[b] - cx) / (15 * c), (s.Y[b] - cy) / 12.5)
        face = face * (1 - .35 * (np.clip(1 - np.abs(d - .9) * 8, 0, 1))[..., None])
    face = face * (.55 + .45 * c)
    inside = .20 * np.array([1.0, .95, .9], np.float32) * (1 - m[..., None]) + face * m[..., None]
    s.im[b] = s.im[b] * (1 - full[..., None]) + inside * full[..., None]


def caught(s):
    t = s.t
    q = ease(t, C["freeze"] - .05, .25)                              # the focus goes to the back of the desk
    if q:
        s.im = s.im * (1 - q) + s.crisp * q
    x, y, tug = 2985, 1896, 4 * sin(24 * t) * (t < C["freeze"])
    s.feet((x - 34, y + 6, 40), (x + 48, y, 40)), s.dark(oval(x - 10, y + 18, 120, 26), .22, 20), s.dark(oval(3122, 1738, 24, 14), .35, 6)
    fr = t >= C["freeze"]
    def m(c):
        toon(c, "mouse", x - .7 * tug, y, .82, rot=-3 - (0 if fr else 4 + .5 * tug), eye="wide" if fr else "pie", look=keys_(t, (C["freeze"], (.45, .1)), (C["freeze"] + .12, (.52, -.5))), mouth="worry" if fr else "teeth", near=(-40, -96, -40), far=(166 + tug, -200, 26, "grip", -12),
             feet=((52, 0, 0), (-46, 6, 0)), head=mix((0, 0, 0), (-8, -10, -14), q), sy=1 + .08 * ring(t, C["freeze"]) * fr)
        for i, (a, b, k, r) in enumerate(((3052, 1590, 1.15, 34), (3040, 1540, .85, 20))):
            g = u(t, C["freeze"] + .15 + .1 * i, .3)
            if g:
                c.sweat(a + 10 * g, b - 16 * g, k * pop(t, C["freeze"] + .15 + .1 * i, .2), r)
    s.toon(m)
    s.camera(*lean_in(1 + .05 * q, (3180, 1500)))


def stare(s):
    t = s.t
    q = u(t, C["stare"], C["turned"] - C["stare"])
    s.camera(*lean_in(1.15 + .40 * q, (3365, 1290)))


def turned(s):
    t = s.t
    q = ease(t, C["turn"], C["round"] - C["turn"])
    turn_face(s, q)
    x, y = 3185, 1540
    plate = 1 - s.mask("biscuit", 1)
    done = ease(t, C["lean2"] - .15, .2)
    s.feet((x - 30, y + 4, 36), (x + 44, y, 36), keep=plate)
    strain = (1 - done) * (3 * sin(30 * t) if 0 < q < 1 else 0)
    dusted = 18 * sin(26 * t) * (C["round"] <= t < C["lean2"] - .1)
    wink = C["wink"] <= t < C["wink"] + .3
    s.toon(lambda c: toon(c, "mouse", x + strain, y, .80, rot=mix(10, 4, done), eye="peek" if wink else ("squeeze" if 0 < q < 1 else "wide") if done < .5 else "flat", look=mix((.4, -.3), (-.2, .1), done), mouth="teeth" if 0 < q < 1 and done < .5 else "smile", head=mix((-14, 4, -6), (-10, -6, -6), done),
                          near=mix((60, -110 + dusted), (-62, -92), done) + (mix(30., -46., done), "grip", 20), far=mix((150 - 20 * abs(sin(pi * q)), -318), (150, -140), done) + (16, "open", mix(-20, -8, done)), feet=((52, 0, 0), (-46, 4, 0))), plate)
    s.camera(*lean_in(mix(1.16, 1.06, ease(t, C["round"], .4)), (3270, 1400)))


def legs(s):
    t = s.t
    s.steam(960, 1560, .34)
    x = 1500 - 225 * u(t, C["legs"], 1.5) if t < C["on"] else 1275 - 70 * u(t, C["on"], .75)
    walk = C["legs"] <= t < C["halt"] or C["on"] <= t < C["hop"]
    a = 2 * pi * (t - C["legs"]) / .5
    hop = u(t, C["hop"], .25)
    squat = arc(t, C["hop"] - .12, .2)
    y0 = 1985 - 40 * u(t, C["on"], .75)
    x, y = x - 190 * hop, y0 - 620 * hop ** .8 + 14 * squat
    bob = 10 * abs(sin(a)) if walk else 0
    feet = ((64 * cos(a), -34 * max(0, sin(a)), -16 * cos(a)), (-64 * cos(a), -34 * max(0, -sin(a)), 16 * cos(a))) if walk else ((62, 0, 0), (-58, 0, 0)) if not hop else ((40, 40, 50), (-30, 30, 60))
    s.feet((x - 58, y0 + 2, 38), (x + 58, y0 - 4, 36), lift=min(1, 3 * hop)), s.dark(oval(x, y0 + 14, 130, 24), .26 * (1 - hop), 18)
    top = np.clip(s.Y - (y - 146), 0, 1)
    s.toon(lambda c: toon(c, "mouse", x, y - bob, .84, flip=True, armless=True, feet=tuple((p, q + bob / .84, r) for p, q, r in feet)), top)
    up = ease(t, C["halt"] + .05, .15) * (1 - ease(t, C["on"] - .12, .1))
    if up:                                                           # is anybody looking?
        side = keys_(t, (C["halt"] + .2, .45), (C["halt"] + .3, -.45))
        def head(c):
            with c.at(x, y - 146 - 118 * up, .84, 0, True):
                h_mouse(c, "wide", "flat", (side, .05))
        s.toon(head)
    s.stamp("biscuit", x, y - 146 - bob, -9 + (5 * sin(a) if walk else 0), .98, .98 * (1 - .08 * squat))
    def hands(c):
        for a_, b_, r, v in ((x - 78, y - 78 - bob, -100, 1), (x + 74, y - 88 - bob, -80, -1)):
            with c.at(a_, b_, .82):
                c.mitt(0, 0, 1.05, r, "grip", v)
    s.toon(hands)
    if t >= C["legs"] + .3 and walk:
        s.dust(x + 90, y0, t - ((t - C["legs"]) % .25), .25, 1, 2)
    s.dust(x + 200 * hop, 1948, C["hop"] + .05, .3, 1, 4)
    s.camera(*lean_in(1.0 + .08 * ease(t, C["legs"], 1.6), (1300, 1850)))


def level(s, x, rx, y=1594, up=7):
    """Everything above the chai, where it meets something rx wide at x."""
    return s.above(x, y, rx, up, -.16)


def dip(s):
    t = s.t
    opening, tea = s.opening, s.tea
    late = t >= C["plop"]
    s.steam(860, 1550, .36), s.steam(1010, 1545, .28, 2.)
    leap = u(t, C["leap"], .25)
    # the biscuit
    bx = 938 + 3 * sin(1.7 * t) * (t < C["shiver"]) + (3 * sin(40 * t) if C["shiver"] <= t < C["plop"] else 0)
    by = keys_(t, (C["dip"] + .1, 1438), (C["dunk"], 1548), (C["lift"], 1551), (C["plop"] - .12, 1478), (C["munch"] - .12, 1480), (C["munch"], 1440))
    bx += keys_(t, (C["munch"] - .12, 0), (C["munch"], 26))
    if C["dunk"] <= t < C["plop"] + .1:
        a = min(1., 4 * (t - C["dunk"]))
        s.dark(oval(bx, 1598, 62, 10, -.16), .45 * a * (by > 1520), 5)
        g = (t * .9) % 1
        s.ripple(bx, 1592, 62 + 16 * g, 12 + 3 * g, .55 * a * (1 - .5 * g), tea, tilt=-.16)
    if late:
        g = t - C["plop"]
        for d in (0, .3):
            if g > d:
                s.ripple(936, 1592, 24 + 90 * (g - d), 5 + 17 * (g - d), .85 * math.exp(-1.6 * (g - d)), tea, tilt=-.16)
        for i, (a, b, r) in enumerate(((914, 1596, 30), (968, 1586, 10))):
            s.stamp(f"crumb{i}", a + 2 * sin(2 * t + i), b + 1.5 * sin(5 * t + i), r + 6 * sin(3 * t), 1., .6, opening)
    if C["soggy"] <= t < C["lift"]:                                  # it is not well
        def bub(c):
            for i in range(5):
                q = ((t - C["soggy"]) * 1.7 + i * .37) % 1
                if t - C["soggy"] > .25 * i:
                    c.oval(bx - 60 + 30 * i, 1596 - .16 * (30 * i - 60) - 3 * q, 7 * q + 1, 5 * q + 1, .9, 2.5, ink=.3)
        s.toon(bub, opening, tint=(.86, .62, .42))
    eat = t >= C["munch"]
    sy, tilt = .74 + .05 * ease(t, C["soggy"], 1.2), 8
    if not eat:
        jag = by + (20 if late else 400) + 6 * np.sin(s.X * .21) + 4 * np.sin(s.X * .47 + 1)
        cut = np.clip((jag - s.Y) / 1.4 + .5, 0, 1) if t >= C["plop"] - .12 else 1.
        s.stamp("biscuit", bx, by, tilt, .60, sy, (level(s, bx, 66, 1590, 5) * cut).astype(np.float32))
    if C["plop"] - .12 <= t < C["plop"] + .05:                       # there it goes
        fy = 1500 + 90 * u(t, C["plop"] - .12, .12)
        s.stamp("biscuit", 938, fy, 14, .60, .74, (np.clip(s.Y - (fy + 14 + 6 * np.sin(s.X * .21)), 0, 1) * level(s, 938, 60, 1592, 5)).astype(np.float32))
    # Mouse
    U = lambda X, Y: ((1096 - X) / .8, (Y - 1646) / .8)
    sit = ((34, 56 + 3 * sin(4 * t), 30 + 5 * sin(4 * t)), (-40, 66 - 3 * sin(4 * t), 14 - 5 * sin(4 * t)))
    X, Y, rot = 1096, 1646, -3
    near, far = U(bx + 48, by - 19) + (34, "grip", 4), U(bx + 30, by - 44) + (26, "grip", -6)
    if t < C["soggy"]:
        eye, mouth, look = "shut", "smile", (.3, .2)
    elif not late:
        eye, mouth, look = ("shut", "smile", (.3, .2)) if t < C["lift"] + .15 else ("pie", "smile", (.4, .3))
    elif not eat:
        eye, mouth = "shut" if C["plop"] + .55 <= t < C["plop"] + .65 else "wide", "o"
        look = keys_(t, (C["plop"] + .35, (.45, .45)), (C["plop"] + .5, (.45, .12)))
        near, far = U(bx + 50, by - 6) + (40, "grip", 10), U(bx + 39, by - 28) + (30, "grip", 4)
    else:
        eye, mouth, look = "wide" if t >= C["look"] else "shut", "teeth" if t >= C["look"] else ("open", "flat")[int((t - C["munch"]) / .085) % 2], (.45, .48)
        near, far = (70, -110, 34, "grip", 40), (110, -120, 26, "grip", 20)
    ant = arc(t, C["look"] + .1, .3)
    hum = 2.5 * sin(3.1 * t) if t < C["shiver"] else 0
    if leap:
        q = leap
        X, Y, rot = mix(1096, 955, q), mix(1646, 1470, q) - 190 * sin(pi * q) * (1 - .3 * q), -3 - 168 * q
        near, far, sit = (120, -330, 10, "open", -80), (90, -340, 10, "open", -90), ((40, 20, 30), (-30, 30, 40))
        eye, mouth = "squeeze", "flat"
    else:
        s.dark(oval(1100, 1650, 40, 56), .28, 12)
    s.toon(lambda c: toon(c, "mouse", X, Y, .80, flip=True, rot=rot + .5 * hum + 7 * ant, eye=eye, look=look, mouth=mouth, near=near, far=far, feet=sit, head=(0, 2 + hum, 6 + hum), sy=1 - .10 * ant + (.07 * ring(t, C["plop"]) if late and not eat else 0)), 1 - np.clip(1 - level(s, 950, 70), 0, 1) * opening if leap else None)
    if late and t < C["plop"] + .6:
        g = t - C["plop"]
        def spray(c):
            for i, (vx, vy, k) in enumerate(((-150, -420, .9), (-70, -520, 1.1), (60, -470, .8), (-230, -330, .7), (130, -380, .7))):
                yy = 1580 + vy * g + 1500 * g * g
                if yy < 1600:
                    drip(c, 936 + vx * g, yy, k, vx, vy + 3000 * g)
        s.toon(spray, tint=(.80, .52, .32))
    s.say("PLOP!", 862, 1222, 84, 18, -8, C["plop"], C["munch"] - .1)
    push = ease(t, C["dunk"], 2.6) * (1 - ease(t, C["plop"] - .08, .12)) + .8 * ease(t, C["plop"] + .3, .3) * (1 - ease(t, C["look"], .3))
    s.camera(*lean_in(1 + .16 * push, (1000, 1540)))


def dive(s):
    t = s.t
    opening, tea = s.opening, s.tea
    g, x = t - C["splash"], 950
    s.steam(860, 1550, .30 * ease(t, C["under"], .5)), s.steam(1010, 1545, .24 * ease(t, C["under"], .5), 2.)
    for k in range(5):
        a = g - .22 * k
        if a > 0:
            s.ripple(x, 1594, 40 + 95 * a, 8 + 18 * a, .9 * math.exp(-1.5 * a) * (1 if k < 4 else .6), tea, tilt=-.16)
    sink = 130 * ease(t, C["under"], .28) - 26 * arc(t, C["splash"], .3)
    kick = 14 * sin(26 * t)
    if t < C["under"] + .3:
        keep = level(s, x, 58, 1592) * np.clip(np.maximum(1010 - s.X, 1535 - s.Y), 0, 1)
        s.dark(oval(x, 1598, 68, 12, -.16), .4, 6)
        s.toon(lambda c: toon(c, "mouse", x, 1500 + sink, .80, rot=176 + .5 * kick, armless=True, feet=((64 + kick, 40 + kick, -26 + 1.6 * kick), (-58 + kick, 52 - kick, 20 + 1.6 * kick))), keep)
    else:
        def bub(c):
            for i, (a, dx, k) in enumerate(((.32, -20, 1.), (.42, 24, .7), (.55, 0, 1.2), (.72, -34, .8), (.85, 12, .6))):
                q = (t - C["under"] - a) / .22
                if 0 <= q < 1:
                    c.oval(x + dx, 1590 - .16 * dx - 6 * q, 15 * k * (.4 + .6 * q), 12 * k * (.4 + .6 * q), .92, 3, ink=.3), c.oval(x + dx - 4 * k, 1585 - .16 * dx - 6 * q, 3 * k, 2.4 * k, 1, 0)
        s.toon(bub, tint=(.88, .66, .46))
    if g < 1:
        r = np.random.default_rng(5)
        V = [(r.uniform(-420, 420), r.uniform(-1050, -520), r.uniform(.7, 1.7)) for _ in range(20)]
        def spray(c):
            for vx, vy, k in V:
                yy = 1570 + vy * (g + .03) + 1450 * g * g
                xx = 950 + vx * .3 + vx * g
                if yy < (1590 if abs(xx - 950) < 120 else 1900):
                    drip(c, xx, yy, k, vx, vy + 2900 * g)
        s.toon(spray, tint=(.80, .52, .32))
    s.say("SPLASH!", 1040, 1150, 106, 20, -5, C["splash"], C["under"])
    j = ring(t, C["splash"], 6, 6)
    s.camera(*lean_in(1.03 + .05 * j, (1000 + 8 * j, 1560 + 10 * j)))


def soak(s):
    t = s.t
    opening, tea = s.opening, s.tea
    x, up = 946, ease(t, C["rise"], .55)
    bob = 3 * sin(1.8 * t)
    s.steam(860, 1545, .40), s.steam(1050, 1530, .34, 2.), s.steam(950, 1420, .16, 4., 240)
    for i, (a, b, r) in enumerate(((1030, 1584, 20), (872, 1605, -30), (1012, 1594, 70))):
        s.stamp(f"crumb{i}", a + 3 * sin(1.1 * t + i), b + 1.2 * sin(1.8 * t + i), r + 8 * sin(t + i), 1., .62, opening)
    s.dark(oval(x, 1600, 70, 12, -.16), .40 * up, 6)
    for k in (0, .5):
        g = (t * .45 + k) % 1
        s.ripple(x, 1597, 66 + 40 * g, 13 + 8 * g, .7 * up * (1 - g), tea, tilt=-.16)
    seen = t >= C["eye"]
    end = t >= C["end"]
    eye = "shut" if not seen or end else "peek" if t < C["wave"] else "pie" if (t - C["wave"]) % 1 < 2 else "shut"
    keep = level(s, x, 62) * np.clip(np.maximum(s.X - 836, 1550 - s.Y), 0, 1)
    turn = ease(t, C["eye"], .3) * (1 - ease(t, C["end"], .25))
    s.toon(lambda c: toon(c, "mouse", x, 1706 + bob + 275 * (1 - up), .80, rot=-5 + 2 * turn, eye=eye, look=(.40, .42), mouth="open" if C["wave"] <= t < C["wave"] + .4 else "smile", armless=True, head=(-4, 6 + 2 * sin(1.8 * t), -8 + 10 * turn + 2.5 * sin(1.2 * t))), keep.astype(np.float32))
    w1, w2 = ease(t, C["arm1"] - .16, .16), ease(t, C["arm2"] - .16, .16)
    wave = ease(t, C["wave"] - .1, .18) * (1 - ease(t, C["end"] - .1, .2))
    def arms(c):
        c.wk = .8 ** -.45 * .8
        for on, a, b, bend, ang, v, kind, lift in ((w1, (x - 40, 1566 + bob), (838, 1610), 16, 116, 1, "grip", 0), (w2, (x + 42, 1556 + bob), mix((1074, 1578), (1128 + 16 * sin(15 * t), 1486), wave), mix(-16, 22, wave), mix(62, -50 + 14 * sin(15 * t), wave), -1 if wave < .5 else 1, "open" if wave > .4 else "grip", 0)):
            if on:
                b = mix((mix(a[0], b[0], .5), b[1] - 90), b, on)
                c.hose(a, b, bend, 14, .74)
                with c.at(*b, .72):
                    c.mitt(0, 0, 1.05, ang, kind, v)
    if w1 == 1:
        s.dark(oval(836, 1630, 24, 20), .26, 6)
    if w2 == 1 and wave < .1:
        s.dark(oval(1080, 1596, 24, 20), .26, 6)
    s.toon(arms, None if up > .6 else keep.astype(np.float32))
    if t >= C["roll"]:                                               # family
        q = u(t, C["roll"], C["park"] - C["roll"])
        slide = 640 * (1 - q) ** 1.7 - 16 * ring(t, C["park"], 2.4, 7) * (t >= C["park"])
        X, Y, k = 1236 + slide, 2020 + .12 * slide, .92
        lag = 34 * sin(9 * t) * (1 - q)
        s.dark(oval(X - 10, Y + 60, 215, 62, .42), .42, 18)
        pts = [(X - 196, Y - 88), (X - 262, Y - 60 + lag * .4), (X - 300 + lag, Y + 20), (X - 250 - lag, Y + 110), (X - 300, Y + 200)]
        def cable(c):
            c.raw(curve(pts), 9, .07)
        s.dark([(a - 6, b + 10) for a, b in pts] + [(a + 6, b + 14) for a, b in pts[::-1]], .3, 5), s.toon(cable)
        s.stamp("mouse", X, Y, 0, k, k)
        s.dark(oval(X + 10, Y - 60, 62, 16, .3), .5, 7)
        hopb = 22 * arc(t, C["park"], .2) + 8 * arc(t, C["park"] + .2, .15)
        s.stamp("biscuit", X + 8 - 10 * ring(t, C["park"], 2, 6) * (t >= C["park"]), Y - 122 - hopb - (4 * abs(sin(16 * t)) if q < 1 else 0), 12 + (5 * sin(16 * t) if q < 1 else 10 * ring(t, C["park"], 2, 6)), .74, .70)
        g = max(arc(t, C["ting1"] - .04, .26), arc(t, C["ting2"] - .02, .34))
        if g:
            s.glow(X + 33, Y - 48, 58, (.55, .95, .25), .9 * g)
    push = ease(t, C["soak"] + .4, 2.6) * (1 - ease(t, C["tag"] - .15, .45))
    s.camera(*lean_in(1.03 + .22 * push, (965, 1600)))


SHOTS = [(C["peek"], "left", peek), (C["keys"], "keys", keys), (C["shush"], "right", shush), (C["cousin"], "right", cousin), (C["caught"], "smile", caught), (C["stare"], "close", stare), (C["turned"], "sharp", turned),
         (C["legs"], "left", legs), (C["dip"], "left", dip), (C["splash"], "left", dive), (C["soak"], "left", soak)]
film = PhotoFilm("sukoon", LENGTH, Path(__file__).with_name("scene.json"), SHOTS, score, bases=dict(left=tea, keys=lit, right=focus, smile=two))

if __name__ == "__main__":
    film.main()
