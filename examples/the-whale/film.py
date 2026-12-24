"""The Whale: a fox in a paper boat, and something very large under the sea. A loop, 9.6 s, wide.

It goes round because nothing depends on when it started: every sway is a whole number of turns a loop, and whatever comes up goes down again before the end.
"""
import math
import numpy as np
from chalkshorts.paper import CREAM, TAU, PaperFilm, Stage, back, circle, pil, sheet, ss
from chalkshorts.paper_cast import bird, boat_back, boat_front, cloud, curl, drop, fluke, fox_body, fox_head, fox_scarf, full, wave_row, whale_body, whale_eye
from score import BARS, FPS, N, NOTES, SECONDS, score

W, H = 1920, 1080
SKY, SUN = "#F8DDBB", "#E9663F"
CUT = dict(
    sky=lambda: full(2300, 1400, SKY, "#FBE8CF", 1, ("#F4B596", 420, 960)),
    sun=lambda: pil(sheet((900, 900), circle(450, 450, 262), SUN, "#F0834F", 2, rim=6, tear=2.4)),
    halo=lambda: pil(sheet((900, 900), circle(450, 450, 345), "#F6C19A", "#F4B086", 3, rim=5, tear=3)),
    halo2=lambda: pil(sheet((1100, 1100), circle(550, 550, 455), "#F8D0AB", "#F6C79F", 4, rim=5, tear=3.4)),
    c1=lambda: pil(cloud(760, 340, 6, "#FCEFDC", "#F7DFC4", 5)), c2=lambda: pil(cloud(560, 290, 5, "#F6C6A8", "#F2B192", 6)),
    c3=lambda: pil(cloud(900, 390, 7, "#F9E4CB", "#F5CFB0", 7)), c4=lambda: pil(cloud(420, 260, 4, "#FCEFDC", "#F6D9BC", 8)),
    whale=whale_body, eye=lambda: whale_eye(False), lid=lambda: whale_eye(True), fluke=fluke, boat0=boat_back, boat1=boat_front,
    body=fox_body, head=lambda: fox_head(False), headz=lambda: fox_head(True), scarf=fox_scarf, bird=bird,
    curl0=lambda: curl(110, "#E3F0EC", "#BFDDD8", 300), curl1=lambda: curl(111, "#9CCBC8", "#7DB8BA", 260),
    curl2=lambda: curl(112, CREAM, "#E8EFE6", 220), drop=lambda: drop(120, "#D5E9E6"), drop2=lambda: drop(121, "#8EC4C4"),
    **{f"w{i}": (lambda i=i: wave_row(i)) for i in range(9)})


def bar_phase(sec):
    """0..1 over the loop, a quarter for each bar as it was played."""
    if sec < BARS[0]:
        sec += SECONDS
    return float(np.interp(sec, BARS, [0, .25, .5, .75, 1])) % 1


def on_note(k, sec, d=.5, o=1.6):
    """0 to 1 with a little overshoot, already moving on the frame nearest note k."""
    a = (round(NOTES[k] * FPS) - 1) / FPS
    return back(a, a + d, sec, o)


def off_note(k, sec, d=.5):
    a = (round(NOTES[k] * FPS) - 1) / FPS
    return 1 - ss(a, a + d, sec)


def draw(p):
    P, f, sec = p.P, p.f, p.sec
    ph0 = bar_phase(sec)
    rj = p.r
    s = lambda k, ph=0: math.sin(TAU * (k * ph0 + ph))
    jit = lambda a=.7: rj.normal() * a                # hands nudging paper between frames
    on = lambda k, d=.5, o=1.6: on_note(k, sec, d, o)
    off = lambda k, d=.5: off_note(k, sec, d)
    ring = lambda k: math.exp(-(sec - NOTES[k]) / .55) * math.cos((sec - NOTES[k]) * 6) if sec >= NOTES[k] - .07 else 0
    tap = sum(math.exp(-(sec - n) / .16) for n in NOTES if sec >= n - .07)   # the boat dips on every note

    # 0 the back breaks the surface, 1 the tail, 2 the face; 8 and 9 take it all down again
    sink = .28 * (1 - off(8, .6)) + .72 * (1 - off(9, .9))
    up = (.56 * on(0) + .16 * on(1) + .28 * on(2)) * (1 - sink)
    tail = on(1, .5, .7) * (1 - sink)
    spray = lambda k: on(k, .45, 2.2) * off(8, .5)    # 4 the low curls, 5 the tall ones, 6 the last curl and the drops
    push = ss(.8, 5, sec) * (1 - ss(7, SECONDS, sec))
    S = p.S = Stage(size=p.film.size, zoom=.13 * push, pan=(10 * s(1), 0), focus=(1120, 560))

    S.put(P["sky"], W / 2, H / 2, (1150, 700), depth=0, shadow=None)
    sx, sy = 1330, 452
    S.put(P["halo2"], sx + jit(.4), sy, (550, 550), depth=.02, rot=2 * s(1), shadow=(6, 14, .2))
    S.put(P["halo"], sx + jit(.4), sy, (450, 450), depth=.03, rot=-2 * s(1), shadow=(6, 14, .22))
    S.put(P["sun"], sx + jit(.4), sy, (450, 450), depth=.04, shadow=(8, 16, .28))
    for n, x, y, d, k, ph, sc in (("c3", 330, 330, .06, 26, .1, 1), ("c2", 1690, 300, .08, 32, .45, 1.05), ("c1", 760, 205, .1, 38, .7, .95),
                                  ("c4", 1560, 170, .12, 44, .2, .95), ("c4", 130, 160, .12, 40, .85, .9)):
        S.put(P[n], x + k * s(1, ph) + jit(.4), y + 5 * s(4, ph), (P[n].width / 2, P[n].height / 2), depth=d, scale=sc, shadow=(16, 20, .26))
    for n, (x, y, sc) in enumerate(((930, 400, .55), (1010, 352, .42), (1080, 405, .36))):
        S.put(P["bird"], x + 24 * s(1, .1 * n), y + 9 * s(4, .2 * n), (100, 70), scale=sc, sx=1, rot=6 * s(8, .3 * n), depth=.12, shadow=(9, 9, .25))

    base = [560, 588, 622, 662, 712, 772, 842, 920, 1010]

    def row(i, blur=0):
        ph = i * .37
        lift = 16 * up * math.exp(-((i - 4.2) / 1.6) ** 2)
        S.put(P[f"w{i}"], W / 2 + (9 + 4 * i) * s(4, ph) + jit(.5), base[i] + (2 + 1.5 * i) * s(4, ph + .25) - lift + jit(.4),
              (1200, 110), depth=.15 + .1 * i, rot=.35 * s(1, ph), shadow=(12 + 2 * i, 14 + 2 * i, .4), blur=blur)

    row(0); row(1); row(2)
    if tail > .01:                                    # the tail, far off behind the back
        S.put(P["fluke"], 300 + jit(.5), 1010 - 400 * tail, (310, 480), rot=-4 + 4 * s(4, .1) + 13 * ring(3) - 13 * ring(7), scale=.5, depth=.42, shadow=(14, 16, .38))
    row(3)
    if up > .01:
        wx, wy, wr = 712 + 14 * s(1), 1320 - 535 * up + 7 * s(4, .3), -8 * up + 3 * (1 - up)
        a = math.radians(wr)
        at = lambda px, py: (wx + .8 * ((px - 750) * math.cos(a) - (py - 600) * math.sin(a)),
                             wy + .8 * ((px - 750) * math.sin(a) + (py - 600) * math.cos(a)))
        bx, by = at(985, 142)
        for j, (n, r0, sc, d, flip) in enumerate((("curl1", -30, .66, 4, -1), ("curl1", 28, .66, 4, 1), ("curl0", -12, .8, 5, -1),
                                                  ("curl0", 10, .8, 5, 1), ("curl2", -2, .5, 6, 1))):
            q = spray(d)
            if q > .02:
                S.put(P[n], bx + jit(.8), by + 14, (60, 430), rot=r0 * (.5 + .5 * q) + 2.5 * s(8, j * .2) + jit(.5), scale=sc * q, sx=flip, depth=.5, shadow=(12, 12, .3))
        for j in range(9):
            q = min(1, max(0, (sec - NOTES[6] + .1) / (1.45 + .05 * (j % 4))))
            if 0 < q < 1:
                vx, vy = (j - 4) * 62 + 12 * math.sin(j * 5), 235 + 70 * math.sin(j * 2.3)
                S.put(P["drop" if j % 2 else "drop2"], bx + vx * q * 1.5, by - vy * 4 * q * (1 - q) * 1.05 + 190 * q * q, (40, 50),
                      rot=(j - 4) * 9 * (1 + q), scale=.42 + .2 * math.sin(math.pi * q), depth=.52, shadow=(12, 10, .3))
        S.put(P["whale"], wx + jit(.5), wy + jit(.5), (750, 600), rot=wr, scale=.8, depth=.5, shadow=(26, 30, .5))
        ex, ey = at(1206, 352)
        blink = 0 <= sec - NOTES[7] + .07 < .7 or f == round(NOTES[3] * FPS)
        S.put(P["lid" if blink else "eye"], ex, ey, (80, 80), rot=wr, scale=.8, depth=.5, shadow=(3, 4, .35))
    row(4)

    lift = on(2, .7) * off(9, 1.1)                    # the swell takes the boat with it
    bx, by = 1420 + 46 * lift + 12 * s(1, .1), 724 - 40 * lift + 6 * s(4, .55) + 5 * tap
    br = 4 * s(4, .3) + 10 * ring(2) - 6 * ring(8)
    a = math.radians(br)
    seat = lambda px, py: (bx + .62 * (px * math.cos(a) - py * math.sin(a)), by + .62 * (px * math.sin(a) + py * math.cos(a)))
    k = dict(depth=.62)
    S.put(P["boat0"], bx, by, (260, 300), rot=br, scale=.62, shadow=(12, 14, .4), **k)
    x, y = seat(0, -14)
    S.put(P["body"], x, y, (130, 270), rot=br * .6, scale=.62, shadow=(8, 8, .4), sx=-1, **k)
    look = on(3, .4) * off(9, .6)
    x, y = seat(2 - 5 * look, -162)
    S.put(P["scarf"], x + 4, y + 22, (190, 62), rot=br + 9 * s(8), scale=.6, sx=-1, shadow=(6, 6, .35), **k)
    S.put(P["headz" if 0 <= sec - NOTES[7] + .07 < .7 or f in (3, 71) else "head"], x + jit(.3), y, (152, 200), rot=br * .4 - 13 * look + 3 * s(4, .7), scale=.6, shadow=(8, 8, .42), **k)
    S.put(P["boat1"], bx, by, (260, 300), rot=br, scale=.62, shadow=(8, 9, .42), **k)
    row(5); row(6); row(7); row(8, blur=3.2)


film = PaperFilm("the-whale", SECONDS, [(0, draw)], CUT, score, fps=FPS, size=(W, H), vignette=.16, loop=True)

if __name__ == "__main__":
    film.main()
