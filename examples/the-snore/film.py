"""The Snore: Bear went to sleep for the winter. Nobody else did. Cut paper, 8 pictures a second, 70 s."""
import math
import numpy as np
from chalkshorts.paper import TAU, PaperFilm, back, ss
from chalkshorts.paper_cast import AX, AY, CAST, gran_arm
from score import *
from sets import CAPS, CUT, NIGHT, WORDS

VW, VH = 1080, 1920
STARS = [(110, 760), (300, 930), (650, 860), (1010, 930), (860, 1090), (90, 1080), (240, 640), (600, 700), (1005, 590), (740, 980), (90, 470), (930, 300),
         (420, 210), (60, 300), (700, 215), (1010, 440), (560, 1010), (330, 760), (90, 910), (790, 190)]
snap = lambda t: (round(t * FPS) - 1) / FPS
hit = lambda t, sec, d=.4, o=1.6: back(snap(t), snap(t) + d, sec, o)
ease = lambda t, sec, d: ss(snap(t), snap(t) + d, sec)


def breath(sec):
    """(chest 0..1, phase, size): what Bear is doing now."""
    for t, v in SNORES:
        u = sec - t + .07
        if 0 <= u < DIN:
            return ss(0, DIN, u) * v, "in", v
        if DIN <= u < DIN + DOUT:
            return (1 - ss(DIN, DIN + DOUT, u)) * v, "out", v
    return 0, "z", 0


def jolt(sec):
    return sum(v * math.exp(-(sec - t) / .22) for t, v in SNORES if v > .7 and 0 <= sec - t + .07 < 1.5)



def who(p, sprite, n, x, y, sc, rot=0, tint=None, sx=1, eyes=False):
    """A friend and their nightcap; the feet are at (x, y)."""
    foot = (150, 300) if n == "mouse" else CAST[n][1]
    p.put(sprite, x, y, foot, scale=sc, rot=rot, sx=sx, tint=tint, shadow=(10, 12, .4))
    hx, hy, hs, i = CAPS[n]
    a = math.radians(rot)
    dx, dy = (hx - foot[0]) * sc * sx, (hy - foot[1]) * sc
    p.put(f"cap{i}", x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a), (100, 170), scale=hs * sc, rot=rot, sx=sx, tint=tint, shadow=(4, 5, .35))
    if eyes:
        p.put(f"eyes-{n}", x, y, foot, scale=sc, rot=rot, shadow=None)


ATTIC, MID, LOW = 806, 1090, 1580                                    # the floors
BEDS = dict(mouse=(540, ATTIC, .64, "q4"), fox=(282, MID, 1, "q3"), hog=(540, MID, 1, "q2"), hare=(798, MID, 1, "q1"))
LIE = dict(mouse=(-32, .58), fox=(-40, .72), hog=(-100, .72), hare=(-32, .56))      # feet below the quilt, and size
STAND = dict(hare=(158, 1604, .74), hog=(262, 1636, .72), fox=(936, 1606, .80), mouse=(820, 1646, .62))
MOUTH = (540, 1392)


def lamp(sec, k):
    """How dark a room is: 0 lit, .5 lights out, .86 the middle of the night. k is 0 attic, 1 middle, 2 Bear's."""
    d = .5 * ease(A0 + (6.2, 4.4, 1.6)[k] * B, sec, .4) * (sec < BANG)
    if F0 <= sec < G0:
        d = .5 * ease(F0 + (5.0, 4.2, 1.4)[k], sec, .4)
    if G0 <= sec < H0:
        d = .5 + .33 * ease(G0 + .3, sec, .8)
    if sec >= AGAIN + 1.6:
        d = (.55, .5, .16)[k]
    return d


def tree(p):
    sec = p.sec
    chest, phase, size = breath(sec)
    J = jolt(sec)
    late_ = sec >= AGAIN + 1.6
    # the camera: whole house, closer for the tickling, closer still for the heap
    c, wx, wy, sy = 1.0, 540, 1000, 1000
    for t, d, to in ((TICKLE - .6, .9, (1.55, 540, 1370, 1130)), (AGAIN - .05, .25, (1.0, 540, 1000, 1000)), (AGAIN + 1.7, 1.6, (1.05, 540, 1400, 1420))):
        q = ease(t, sec, d)
        c, wx, wy, sy = (u + (v - u) * q for u, v in zip((c, wx, wy, sy), to))
    p.look(c, wx, 540 + 9 * J * math.sin(sec * 61), wy, sy - 16 * J * abs(math.sin(sec * 47)))

    p.bg("night", VW / 2, VH / 2, shadow=None)
    for k, (x, y) in enumerate(STARS[:15]):
        p.bg(f"star{k % 2}", x, y * .72 + 10, scale=.44 + .05 * p.s(1, k * .2), rot=k * 23 + 14 * J * (-1) ** k, shadow=(8, 8, .35))
    p.bg("moon", 120, 590, scale=.40, rot=-18 + 6 * J * math.sin(sec * 40), shadow=(14, 18, .4))
    for n, y in (("hill2", 1330), ("hill1", 1450)):
        p.put(n, 540, y, (1280, 150), shadow=(18, 24, .3))
    p.put("snow", 540, 1610, (1280, 145), shadow=(16, 22, .35))
    p.put("trunk", -80, 480, (0, 0), shadow=(18, 24, .4))
    tint = [(NIGHT, lamp(sec, k)) if lamp(sec, k) > .02 else None for k in range(3)]
    p.put("attic", 340, ATTIC - 168, (0, 0), tint=tint[0], shadow=None), p.put("mid", 125, MID - 284, (0, 0), tint=tint[1], shadow=None), p.put("low", 125, LOW - 462, (0, 0), tint=tint[2], shadow=None)
    for k, x in enumerate((206, 874)):
        p.put("picture", x, 1190, (85, 20), scale=.72, rot=(-1) ** k * 26 * J * math.cos(sec * 17) + (9 * (-1) ** k if sec > SHOT3 else 0), tint=tint[2], shadow=(6, 8, .35))

    # up and down the stairs, which are not shown
    down = lambda t0, t1, i: ss(t0 + .09 * i, t0 + .09 * i + .5, sec) - ss(t1 + .16 * i, t1 + .16 * i + .55, sec)
    heap = ease(AGAIN + 1.5, sec, .5)
    pose = {}
    for i, n in enumerate(("hare", "fox", "hog", "mouse")):
        pose[n] = max(0, down(C0 - .25, F0 + 1.4, i) + (ss(H0 + .5 + .12 * i, H0 + 1.0 + .12 * i, sec) if sec > G0 else 0))
    woke = BANG - .05 <= sec < F0 + 1.2
    for i, n in enumerate(("mouse", "fox", "hog", "hare")):
        x, y, s, q = BEDS[n]
        k = 0 if n == "mouse" else 1
        hop = 34 * J * abs(math.sin(sec * 24 + i)) * (1 if sec < AGAIN + 1.5 else .3)
        p.put("head1", x, y - hop + 4, (127, 180), scale=s, tint=tint[k], shadow=(6, 8, .35)), p.put("pil1", x, y - 96 * s - hop, (110, 66), scale=s * .96, tint=tint[k], shadow=(4, 5, .3))
        if pose[n] <= .02 and not heap:                              # in bed
            dy, sc = LIE[n]
            up = 30 * J * abs(math.sin(sec * 20 + i * 2))
            if sec < BANG - .05:
                shut = sec > A0 + dict(mouse=6.4, fox=4.5, hog=3.6, hare=5.2)[n] * B or (sec * .9 + i * .3) % 2 < .16
                mode = "shut" if shut else "open"
            elif woke:
                mode = "wow" if phase != "z" or sec < BANG + 2.2 else "open"
            else:
                mode = "shut"
            dark = G0 + .3 < sec < H0
            wide = dark and sec >= EYES[n] - .07 and not (G0 + 6.05 < sec < G0 + 6.25) and not (sec * 1.3 + i * .37) % 3 < .10
            if H0 <= sec < H0 + 1.2:
                mode = "wow"
            who(p, f"{n}-{mode}", n, x, y + dy - hop - up, sc, rot=2 * p.s(.2, i * .3), tint=tint[k], eyes=wide)
        p.put(BEDS[n][3], x, y - hop + 6, (135, 126), scale=s * (1 + .10 * J), tint=tint[k], shadow=(5, 7, .35))

    # Bear
    roll = ease(F0 + .2, sec, .5) * (1 - ease(AGAIN - .1, sec, .2))
    sat = SIT <= sec + .07 and sec < SHOT3 + DIN
    lift = 40 * chest
    p.put("head0", 540, LOW + 6, (300, 330), tint=tint[2], shadow=(12, 16, .4)), p.put("pil0", 540, LOW - 236, (220, 105), scale=1.08, tint=tint[2], shadow=(8, 10, .35))
    itch = TICKLE + .5 < sec < AGAIN - .07
    face = "itch" if itch and (sec * 4) % 2 < 1.2 else {"in": "in", "out": "out", "z": "z"}[phase]
    sniff = 14 * sum(math.exp(-abs(sec - t) / .10) for t in (AGAIN - .95, AGAIN - .45))
    who(p, f"bear-{face}", "bear", 540 + 6 * J * math.sin(sec * 50), LOW - 22 - .55 * lift - sniff, .84 * (1 + .03 * chest), rot=7 * roll + 1.5 * p.s(.2), tint=tint[2], sx=1)
    if sat:                                                          # Whale, being helpful
        u = ss(E0 + .7, SIT, sec)
        y = -200 + (LOW - 118 + 200) * u ** 2 + (14 * math.exp(-(sec - SIT) / .15) * math.cos((sec - SIT) * 40) if sec > SIT else 0) - 46 * chest
        mode = "wow" if sec > SHOT3 - .05 else "open" if (sec * 1.2) % 2 > .2 else "shut"
        who(p, f"whale-{mode}", "whale", 540, y, .50, rot=3 * J * math.sin(sec * 30))
    elif E0 + .6 < sec < SIT:
        u = ss(E0 + .6, SIT, sec)
        who(p, "whale-open", "whale", 540, -100 + (LOW - 118 + 100) * u ** 2, .50)
    p.put("q0", 540, LOW + 12, (320, 240), scale=1 + .055 * chest, tint=tint[2], shadow=(10, 13, .4))

    # the pillows
    def fly(t, x1, y1, d=1.0, h=900, spin=500):
        u = min(1, (sec - t) / d)
        return MOUTH[0] + (x1 - MOUTH[0]) * u, MOUTH[1] + (y1 - MOUTH[1]) * u - h * 4 * u * (1 - u), spin * u
    if C0 + .3 < sec < F0 + 3:
        if sec < SHOT1 + DIN:
            q = ss(C0 + .35, PAT, sec)
            suck = 1 - .25 * chest * (sec > SHOT1)
            p.put("one", 540 - 420 * (1 - q), MOUTH[1] - 30 - 260 * math.sin(math.pi * q) * (q < 1), (150, 95), scale=1.12 * suck, rot=-30 * (1 - q) + 5 * J * math.sin(sec * 44), shadow=(12, 14, .4))
        elif sec < D0 + 3.8:                                         # and it lands on Fox
            x, y, r = fly(SHOT1 + DIN, STAND["fox"][0], STAND["fox"][1] - 232, .80, 760)
            if sec < SHOT1 + DIN + .8:
                p.put("one", x, y, (150, 95), scale=1.12, rot=r, shadow=(16, 20, .35))
    if D0 + .4 < sec < SHOT2 + DIN:
        q = ss(D0 + .45, BIG, sec)
        suck = 1 - .42 * chest * (sec > SHOT2 - .07)
        p.put("big", 540, MOUTH[1] - 40 - 640 * (1 - q), (320, 195), scale=1.0 * suck, rot=6 * J * math.sin(sec * 44), shadow=(16, 20, .42))

    # out of bed
    for i, n in enumerate(("fox", "hare", "hog", "mouse")):
        q = pose[n]
        if q <= .02 or heap:
            continue
        x0, y0 = BEDS[n][0], BEDS[n][1]
        x1, y1, s1 = STAND[n]
        tick_ = n == "mouse" and sec > TICKLE - .5
        x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - 160 * 4 * q * (1 - q)
        s = LIE[n][1] + (s1 - LIE[n][1]) * q
        hop = 60 * J * abs(math.sin(sec * 22 + i)) + (10 * abs(math.sin(sec * 9 + i)) if H0 + 1 < sec < TICKLE else 0)
        mode = "wow" if J > .1 or (phase != "z" and sec < F0) or F0 - 1.6 < sec < F0 + 1.4 else "open"
        if tick_:                                                    # on Bear's chest, with a feather
            v = ss(TICKLE - .5, TICKLE - .05, sec)
            w = 9 * math.sin(sec * 25) * (TICKLE < sec < AGAIN - 1.0)
            x, y = x1 + (432 - x1) * v, y1 + (1424 - y1) * v - 130 * 4 * v * (1 - v)
            if sec < AGAIN + .9:
                p.put("feather", x + 60 + 6, y - 44, (53, 214), scale=.52, rot=38 + w, shadow=(5, 7, .35))
                who(p, "hang-shut" if sec < TICKLE else "hang-wow", "mouse", x, y - 40 * J, .60, rot=2 * p.s(1))
            else:
                who(p, "up-mouse-wow", "mouse", x, y - 60 * J, .60)
            continue
        pre = "up-" if n in ("hare", "mouse") else ""
        who(p, f"{pre}{n}-{mode}", n, x, y - hop, s, rot=3 * p.s(.5, i * .3))
        if n == "fox" and SHOT1 + DIN + .8 <= sec < D0 + 1.5:
            p.put("one", x, y - 262 * s - hop, (150, 95), scale=1.0, rot=8, shadow=(8, 10, .4))

    # the heap
    if heap:
        for n, x, y, sc, turn, k in (("fox", 300, 1486, .84, -64, 0), ("hare", 770, 1500, .80, 66, 1), ("hog", 610, 1482, .78, 6, 2), ("mouse", 470, 1452, .62, -10, 3)):
            q = min(1.05, hit(AGAIN + 1.45 + .12 * k, sec, .35, 1.2))
            if q > .02:
                h = CAST[n][2] if n != "mouse" else 150
                p.put(f"{n}-shut", x, y - 1.0 * lift - 300 * (1 - q), ((150 if n == "mouse" else CAST[n][1][0]), (300 if n == "mouse" else CAST[n][1][1]) - h / 2), scale=sc, rot=turn + 1.5 * p.s(.3, k * .3), shadow=(10, 12, .42))
                a = math.radians(turn)
                hx, hy, hs, i = CAPS[n]
                fx, fy = (150, 300) if n == "mouse" else CAST[n][1]
                dx, dy = (hx - fx) * sc, (hy - fy + h / 2) * sc
                p.put(f"cap{i}", x + dx * math.cos(a) - dy * math.sin(a), y - lift - 300 * (1 - q) + dx * math.sin(a) + dy * math.cos(a), (100, 170), scale=hs * sc, rot=turn, shadow=(4, 5, .35))

    p.put("snow", 540, 1700, (1280, 145), shadow=(16, 22, .35))
    # feathers, everywhere
    if sec >= SHOT2 + DIN - .05:
        u = sec - SHOT2 - DIN + .05
        for k in range(70):
            r = np.random.default_rng(800 + k)
            a, v = r.random() * TAU, 260 + 520 * r.random()
            x = 540 + v * math.cos(a) * (1 - math.exp(-u * 2.6)) + 26 * math.sin(u * 2 + k)
            y = 1330 + .8 * v * math.sin(a) * (1 - math.exp(-u * 2.6)) + 60 * u * u + 40 * u
            end = 1640 + 190 * r.random()
            if y < end or k % 3 == 0:
                p.put("feather", x, min(y, end), (55, 130), scale=.30 + .22 * r.random(), rot=(120 * u + 50 * k) if y < end else 80 + 20 * k, shadow=(5, 7, .3))
    # Whale, from above, and again
    if SHOT3 + DIN <= sec:
        u = sec - SHOT3 - DIN
        T_ = FELL - SHOT3 - DIN
        if u < T_:
            v = u / T_
            x, y, r = 540 - 296 * v, LOW - 118 + (1896 - LOW + 118) * v - 2300 * 4 * v * (1 - v), -360 * v
            who(p, "whale-wow", "whale", x, y, .50 - .12 * v, rot=r)
        else:
            b = 22 * math.exp(-(sec - FELL) / .16) * math.cos((sec - FELL) * 38) if sec > FELL else 0
            dark = G0 + .3 < sec < H0
            m = "wow" if sec < F0 + .4 else "shut" if sec < G0 or late_ or (dark and sec < EYES["whale"]) else "wow"
            if dark and G0 + 6.05 < sec < G0 + 6.25:
                m = "shut"
            who(p, f"whale-{'open' if m == 'wow' else m}", "whale", 244, 1896 + b - 26 * J * abs(math.sin(sec * 20)) - .3 * lift * late_, .38, tint=(NIGHT, .42) if dark else None)
    p.put("snail", 880, 1866 - 18 * J * abs(math.sin(sec * 26)), (230, 300), scale=.62, sx=-1, shadow=(10, 12, .4))      # slept through the lot

    # what a snore looks like
    for t, v in SNORES:
        u = sec - t - DIN * .55
        if 0 < u < 2.4 and t < GR:
            for k in range(3):
                w = u - .28 * k
                if 0 < w < 1.7:
                    p.put(f"z{k}", MOUTH[0] + 120 + (150 + 70 * k) * w * (.6 + .5 * v) + 24 * math.sin(w * 5 + k), MOUTH[1] - 70 - (430 + 160 * v) * w, scale=(.26 + .40 * w) * (.55 + .55 * v), rot=12 * math.sin(w * 4 + k), op=1 - ss(1.2, 1.7, w), shadow=(8, 10, .35))
    for k in range(24):
        r = np.random.default_rng(300 + k)
        y = (r.random() * 2100 + sec * (150 + 110 * r.random())) % 2100 - 90
        x = r.random() * 1080 + 40 * math.sin(sec * .9 + k)
        if not 110 < x < 970 or y < 540:
            p.bg(f"snow{k % 3}", x, y, scale=.42 + .45 * r.random(), rot=60 * sec + 40 * k, shadow=(8, 9, .25))


def next_door(p):
    sec = p.sec
    J = jolt(sec)
    hop = lambda k=0, a=46: a * J * abs(math.sin(sec * 23 + k))
    p.S.z, p.S.f, p.S.pan = 0, (0, 0), (10 * J * math.sin(sec * 60), 8 * J * math.sin(sec * 51))
    WY, dusk = 600, ("#22346E", .74)
    p.put("wall", VW / 2, 950, (620, 1050), scale=1.03, tint=dusk, shadow=None)
    p.put("window", VW / 2, WY, (540, 0), shadow=None)
    blink = (sec - GR) % 2.6 > 2.42
    gy = WY + 905 - hop(1, 17)
    p.put("granblink" if blink else "gran", VW / 2, gy, (380, 900), scale=.90, shadow=(20, 26, .4))
    p.put("muffler", VW / 2, gy - 556, (280, 270), scale=.90, rot=2 * p.s(.4), shadow=(12, 16, .4))
    p.put("frame", VW / 2, WY, (540, 0), tint=(NIGHT, .34), shadow=(8, 10, .3))
    for s in (-1, 1):                                                # both hands on the pillow, for good
        b = np.array([(s * 270, 1500), (s * 340, 1330), (s * 312, 1110), (s * 206, 972)], float) + (540, WY - 560)
        p.S.put(gran_arm(b - (0, 40), -s), AX, AY + 40 - hop(1, 17), (0, 0), depth=.75, shadow=(10, 13, .42))
    p.put("sill", VW / 2, WY + 880, (540, 40), tint=(NIGHT, .34), shadow=(12, 16, .4))
    p.put("pot0", 170, WY + 908 - hop(0, 90), (120, 284), scale=1.05, rot=8 * J * math.sin(sec * 30), shadow=(14, 16, .4)), p.put("pot1", 912, WY + 908 - hop(2, 90), (120, 284), rot=-8 * J * math.sin(sec * 27), shadow=(14, 16, .4))
    for t, v in SNORES[-2:]:
        for k in range(5):
            w = sec - t - .35 - .22 * k
            if 0 < w < 2.2:
                p.put(f"z{k % 3}", -90 + 620 * w, 1660 - 150 * k * .55 - 190 * w + 26 * math.sin(w * 5 + k), scale=.55 + .28 * w, rot=12 * math.sin(w * 4 + k), op=1 - ss(1.7, 2.2, w), shadow=(10, 12, .4))


film = PaperFilm("the-snore", LENGTH, [(0, tree), (GR, next_door)], CUT, score, WORDS)

if __name__ == "__main__":
    film.main()
