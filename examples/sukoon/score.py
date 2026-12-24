"""Sukoon's score and its clock.

The tune is our own: a pizzicato tiptoe in A minor that stops whenever Mouse is heard, and a lullaby in C once he is in the chai.
No recording and nobody else's melody. An eighth note is a quarter of a second, three drawings. CUE holds film times; the pictures read them from here.
"""
import numpy as np
from chalkshorts.sound import *

E, LENGTH = .25, 35.5
CUE = dict(peek=0., eyes=.25, duck=1.25, lean=1.5, spot=2., zip=2.5,
           keys=3., step1=3.25, step2=3.75, clack=4.25, clack2=5., run=5.75, gone=6.6,
           shush=7., reach=7.5, notice=8., shh=8.25, hush=9.25, cousin=10., tail=10.5, family=11., hug=11.25, blink=12.25,
           caught=13., freeze=13.5, stare=14.1, turned=15., turn=15.25, round=15.75, lean2=16., wink=16.5,
           legs=17., halt=18.5, on=19., hop=19.75, dip=20., dunk=20.5, soggy=22., shiver=23.25, lift=23.5, plop=24., munch=25., look=25.4, leap=25.75,
           splash=26., under=27., soak=28., rise=28.25, arm1=28.75, arm2=29., tag=32., roll=32.25, park=33.25, eye=33.5, wave=33.75, ting1=34.25, ting2=34.5, end=35.)
# (eighth, note): two bars of tiptoe, a grander answer
P1 = [(0, 69), (1, 72), (2, 76), (3, 75), (4, 76), (6, 69), (7, 71)]
P2 = [(0, 77), (1, 76), (2, 74), (3, 72), (4, 71), (6, 68), (7, 64)]
P3 = [(0, 69), (1, 72), (2, 76), (3, 81), (4, 80), (5, 76), (6, 74), (7, 71)]
AM, E7, C_, F_, G7 = (45, (57, 60, 64)), (40, (56, 62, 64)), (48, (60, 64, 67)), (41, (57, 60, 65)), (43, (59, 62, 65))


def score():
    b, C = Band(LENGTH), CUE

    def tip(at, notes, ch=AM, v=1., until=99., march=False, up=0):
        for k, m in notes:
            t = at + k * E
            if t < until - .01:
                b.add(pluck(m + up), t, .36 * v, -.1), b.add(marimba(m + up), t, .17 * v)
                if march:
                    b.add(fiddle(m + up, .13), t, .07 * v, -.3)
        for k in range(4):
            t = at + 2 * k * E
            if t < until - .01:
                b.add(pluck(ch[0] - (0 if k % 2 == 0 else 5)), t, .34 * v, .25)
                if march:
                    b.add(tuba(ch[0] - (0 if k % 2 == 0 else 5), .14), t, .15 * v)
                if t + E < until - .01:
                    for n in ch[1]:
                        b.add(pluck(n), t + E, .07 * v, .2)

    def clack(t, v=1., seed=1):
        """A key going down, and coming back up."""
        for d, q in ((0, 1), (.07, .4)):
            b.add(noise(.05, 900, 7000, seed) * np.exp(-secs(.05) / .008), t + d, 2.1 * v * q), b.add(np.sin(2 * np.pi * 240 * secs(.12)) * np.exp(-secs(.12) / .025), t + d, 1.1 * v * q)

    def ding(t, *ms, v=.12):
        for k, m in enumerate(ms):
            b.add(glock(m), t + .09 * k, v, .15)

    def zipp(t, d=.3, v=.10):
        b.add(slide(320, 1500, d), t, v), b.add(noise(d, 900, 6000, 5) * np.hanning(int(d * SR)), t, .22 * v / .1)

    def drops(t, n=9, seed=2):
        r = np.random.default_rng(seed)
        for k in range(n):
            f, d = 700 + 900 * r.random(), .07
            u_ = secs(d)
            b.add(np.sin(2 * np.pi * (f * u_ + 2600 * u_ ** 2)) * np.exp(-u_ / .02), t + .12 + .07 * k + .05 * r.random(), .10, r.random() * 1.2 - .6)

    # behind the mug
    tip(C["peek"], P1, until=C["spot"]), b.add(boing(260, .2), C["eyes"], .07), b.add(slide(700, 380, .14), C["duck"], .05), ding(C["spot"], 88, 93), zipp(C["zip"])
    # the keyboard
    tip(C["keys"], P1, until=C["clack"], v=.42)
    clack(C["step1"], .28), clack(C["step2"], .34), clack(C["clack"], 1.5), b.add(noise(.4, 700, 6000, 11) * np.exp(-secs(.4) / .055), C["clack"], 1.5), b.add(thud(.9), C["clack"], .85), b.add(tuba(33, .5), C["clack"] + .1, .20), clack(C["clack2"], .55, 4)
    for k in range(8):
        clack(C["run"] + .11 * k, .9 - .05 * k, k), b.add(marimba(64 + 2 * k), C["run"] + .11 * k, .22)
    zipp(C["gone"] - .1, .25, .07)
    # shh
    tip(C["shush"], P2, E7, until=C["notice"]), b.add(tick(), C["notice"], .5), b.add(boing(420, .16), C["notice"], .09)
    d = .85
    b.add(noise(d, 2600, 9500, 5) * np.minimum(1, secs(d) / .05) * np.clip((d - secs(d)) / .35, 0, 1), C["shh"], .30, -.2)
    for k in range(2):
        b.add(tick(k == 1), C["hush"] + .25 * k, .35)
    # family
    tip(C["cousin"], [(0, 69), (2, 71)], AM, .8, until=C["family"]), ding(C["family"], 84, 88, 91)
    for k, (m, n) in enumerate(((65, 1), (69, 1), (72, 1), (77, 2), (76, 1), (72, 1))):
        t = C["hug"] + E * sum((1, 1, 1, 2, 1, 1)[:k])
        b.add(fiddle(m, n * E * .95), t, .17, -.2), b.add(marimba(m), t, .16)
    for t, ch in ((C["hug"], F_), (C["hug"] + .75, C_), (C["hug"] + 1.25, F_)):
        b.add(pluck(ch[0]), t, .30, .2), [b.add(pluck(n), t + E, .08, .2) for n in ch[1]]
    b.add(boing(190, .3), C["hug"] + .1, .14), ding(C["blink"], 96, 100, v=.07)
    # somebody is watching
    tip(C["caught"], P1, until=C["freeze"]), b.add(tick(), C["freeze"], .4)
    for m in (40, 41, 46):
        b.add(tuba(m, .75), C["stare"], .20)
    for k in range(int((C["turned"] - C["stare"]) / .08)):
        b.add(fiddle(88 + k % 2, .06), C["stare"] + .08 * k, .035 + .003 * k, .3)
    b.add(hinge(True), C["turn"], .20, .2), b.add(tick(), C["round"], .8), b.add(thud(.3), C["round"], .22)
    for k, m in enumerate((76, 75, 74, 69)):                         # pleased with himself
        b.add(pluck(m), C["lean2"] + .125 * k, .34, -.1), b.add(marimba(m), C["lean2"] + .125 * k, .14)
    b.add(pluck(45), C["lean2"], .3), b.add(pluck(40), C["lean2"] + .375, .3), ding(C["wink"], 93)
    # a biscuit with legs
    tip(C["legs"], P3, until=C["halt"], march=True, v=1.05), b.add(boing(300, .2), C["halt"], .10), b.add(tick(True), C["halt"] + .25, .3)
    tip(C["on"], P2, E7, until=C["hop"], march=True, v=1.05)
    for t0, t1 in ((C["legs"], C["halt"]), (C["on"], C["hop"])):
        for k in range(int((t1 - t0) / .125)):
            b.add(tick(k % 2 == 0), t0 + .125 * k, .13, .4 - .05 * k)
    b.add(slide(300, 1250, .28), C["hop"], .11)
    # bliss, then too much of it
    b.add(glug(1), C["dunk"], .30)
    for i, ch in enumerate((C_, AM, F_)):
        t = C["dip"] + 1.0 * i + .25
        b.add(pluck(ch[0]), t, .24, .2)
        for k in range(4):
            b.add(glock((ch[1] + (ch[1][0] + 12,))[k] + 12), t + E * k, .055 * (1 - .15 * i), .2)
    for k, (m, n) in enumerate(((76, 2), (79, 2), (84, 3), (83, 1), (81, 4))):
        b.add(fiddle(m, n * E), C["dip"] + .25 + E * sum((2, 2, 3, 1, 4)[:k]), .075, -.2)
    for k, t in enumerate((C["soggy"], C["soggy"] + .45, C["soggy"] + .8, C["shiver"] - .1)):
        b.add(glug(2 + k), t, .13 + .03 * k)
    for k in range(6):
        b.add(fiddle(80 + k % 2, .06), C["shiver"] + .08 * k, .05)
    # plop
    t = secs(.28)
    b.add(np.sin(2 * np.pi * np.cumsum(190 + 620 * (t / .28) ** 2) / SR) * np.exp(-t / .07) * np.minimum(1, t / .004), C["plop"], .85), drops(C["plop"], 5)
    for k, (m, d) in enumerate(((52, .2), (51, .32))):
        b.add(tuba(m, d), C["plop"] + .5 + .25 * k, .30)
    for k in range(3):
        b.add(noise(.07, 700, 4200, 20 + k) * np.exp(-secs(.07) / .02), C["munch"] + .06 + .11 * k, .55)
    b.add(tick(), C["look"], .35), b.add(noise(.26, 500, 3500, 8) * np.linspace(0, 1, int(.26 * SR)) ** 1.5, C["look"] + .08, .22), b.add(slide(500, 1300, .25), C["leap"], .12)
    d = 1.3
    u_ = secs(d)
    b.add(noise(d, 250, 6500, 4)[:len(u_)] * (np.exp(-u_ / .16) + .25 * np.exp(-u_ / .5)), C["splash"], 1.15), b.add(thud(1.4), C["splash"], .9), b.add(cymbal(1.2, 6), C["splash"], .10), drops(C["splash"], 16, 3)
    for k in range(5):
        b.add(glug(k), C["splash"] + .35 + .13 * k, .16)
    for k, t in enumerate((.1, .32, .5, .72)):
        b.add(glug(3 + k), C["under"] + t, .16 - .03 * k)
    # sukoon
    b.add(glug(1), C["rise"], .16)
    d = 1.5
    b.add(voice(((0, 330), (.25, 392), (1, 262)), ((0, "a"), (.7, "a"), (1, "u")), d, breath=.12) * env(secs(d), d, .16, .7), C["rise"] + .2, .26)
    b.add(thud(.25), C["arm1"], .22), b.add(thud(.25), C["arm2"], .22)
    for i, ch in enumerate((C_, AM, F_, G7)):
        t = C["soak"] + .25 + i * .9375
        b.add(pluck(ch[0]), t, .26, .2)
        for k in range(5):
            b.add(marimba((ch[1] + (ch[1][1], ch[1][2]))[k]), t + .1875 * k, .10, .3)
    for k, (m, n) in enumerate(((79, 2), (84, 2), (83, 1), (81, 3), (77, 2), (81, 2), (79, 3), (76, 1), (74, 3))):
        b.add(glock(m), C["soak"] + .25 + .1875 * sum((2, 2, 1, 3, 2, 2, 3, 1, 3)[:k]), .12, .1), b.add(fiddle(m - 12, n * .18), C["soak"] + .25 + .1875 * sum((2, 2, 1, 3, 2, 2, 3, 1, 3)[:k]), .06, -.3)
    # the cousin
    d = C["park"] - C["roll"]
    u_ = secs(d)
    b.add(noise(d, 160, 1500, 9)[:len(u_)] * np.minimum(1, u_ / .2) * (.7 + .3 * np.sin(2 * np.pi * 17 * u_)), C["roll"], .20, .5)
    tip(C["roll"], [(0, 69), (1, 72), (2, 76), (3, 81)], AM, .8, until=C["park"], march=True)
    b.add(thud(.7), C["park"], .40, .3), b.add(boing(240, .3), C["park"] + .08, .12, .3), b.add(tick(), C["eye"], .3)
    ding(C["wave"], 88), ding(C["ting1"], 96, v=.13), ding(C["ting2"], 100, v=.13)
    for n in (36, 48, 55, 60, 64, 67, 72):
        b.add(pluck(n), C["end"], .17), b.add(fiddle(n, .2), C["end"], .035)
    ding(C["end"], 96, v=.10)
    return b
