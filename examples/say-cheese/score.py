"""Say Cheese!'s score and its clock.

Chopin, Waltz Op. 64 No. 1, the Minute Waltz, 1847, public domain; the notes from Mutopia's public-domain typesetting. No recording.
Every run of the tune climbs to one high note, and the shutter gets there first. CUE holds film times; the pictures read them from here.
"""
import numpy as np
from chalkshorts.sound import *

Q, MAD = .25, 1 / 6                                                  # a quarter note, posing and quarrelling
LENGTH = 34.
CUE = dict(start=0., press1=.9, dash1=2.25, trip=3.2, click1=4., land1=4.6, again=7.25, press2=7.5, dash2=8., spot=8.75, ah1=9.5, ah2=10.35, choo=11.25, click2=11.4, land2=12., third=14.25, press3=14.5, spot3=15., more=15.25, push=16.25, click3=17.5, land3=18.1,
           quarrel=20., topple=22.1, heap=22.6, giggle=23.3, laugh=23.7, snail=23.9, bump=26.4, click4=26.9, land4=27.5, wall=30.25, end=31.5, last=32.5)
AB, DB = 68, 61
# (beat, note, beats): the opening, up to the high note and the bars after it
TUNE = [(8, 67, .5), (8.5, 68, .5), (9, 72, .5), (9.5, 70, .5), (10, 67, .5), (10.5, 68, .5), (11, 72, .5), (11.5, 70, .5)]
TUNE += [(12 + 2 * k + .5 * j, m, .5) for k in range(4) for j, m in enumerate((67, 68, 72, 70))] + [(20, 67, .5), (20.5, 68, .5), (21, 70, .5), (21.5, 72, .5), (22, 73, .5), (22.5, 75, .5), (23, 77, .5), (23.5, 78, .5)]
PEAK = [(24, 82, 1.5), (25.5, 80, .5), (26, 78, .5), (26.5, 77, .5), (27, 77, .5), (27.5, 75, .5), (28, 75, .5), (28.5, 74, .5), (29, 75, 1), (30, 82, 1.5), (31.5, 80, .5), (32, 78, .5), (32.5, 77, .5), (33, 77, .5), (33.5, 75, .5), (34, 74, .5), (34.5, 75, .5), (35, 77, .5), (35.5, 70, .5)]
I, V = (49, 53), (44, 51)                                            # the two chords of it: basses, then what goes over them
CHORD = {49: (56, 61, 65), 53: (56, 61, 65), 44: (56, 60, 66), 51: (56, 60, 66)}
ha = np.random.default_rng(5)


def score():
    b, C = Band(LENGTH), CUE

    def play(notes, at, first, q=Q, v=1., voice_="band", up=0, until=99.):
        for beat, m, d in notes:
            t = at + (beat - first) * q
            if t < until - .01:
                if voice_ == "box":
                    b.add(glock(m + 12 + up), t, .10 * v, .1)
                else:
                    b.add(marimba(m + up), t, .26 * v, .05), b.add(fiddle(m + up, max(.08, d * q * .85)), t, .09 * v, -.25)

    def comp(at, bars, q=Q, v=1., until=99.):
        for i, root in enumerate(bars):
            t = at + 3 * i * q
            if t < until - .01:
                b.add(pluck(root - 12), t, .32 * v, .3), b.add(tuba(root - 12, .16), t, .13 * v)
            for k in (1, 2):
                if t + k * q < until - .01:
                    for n in CHORD[root]:
                        b.add(pluck(n), t + k * q, .075 * v, .2)

    def click(t):
        b.add(tick(), t, 1.), b.add(noise(.03, 1500, 12000, 3) * np.exp(-secs(.03) / .006), t, 1.5)
        d = 1.1
        u = secs(d)
        b.add(noise(d, 300, 7000, 4)[:len(u)] * np.exp(-u / .16), t + .02, 1.05), b.add(np.sin(2 * np.pi * (70 * u + 3 * np.exp(-u / .04))) * np.exp(-u / .14), t + .02, .95)

    def land(t):
        b.add(noise(.09, 400, 5000, 6) * np.exp(-secs(.09) / .018), t, .85), b.add(thud(.45), t, .60)

    def wah(t, notes, v=.2):
        """What the picture thinks of itself."""
        for k, (m, d) in enumerate(notes):
            y = voice(((0, hz(m)), (1, hz(m) * .985)), ((0, "u"), (.45, "a"), (1, "u")), d, breath=0)
            b.add(y * env(secs(d), d, .03, .08), t + sum(x for _, x in notes[:k]), v, -.1)

    def ticks(a, z):
        for k in range(int((z - a) / .5) + 1):
            if a + .5 * k < z - .05:
                b.add(tick(k % 2 == 1), a + .5 * k, .22, .3)

    def feet(a, z, step=.0625, v=.13):
        for k in range(int((z - a) / step)):
            b.add(tick(k % 2 == 0), a + step * k, v, -.3)

    # one: the tune is already running, and so, soon, is Fox
    play(TUNE, 0, 8, until=C["click1"]), comp(4 * Q, (49, 53, 49, 53), until=C["click1"])
    b.add(boing(300, .25), C["press1"], .12), ticks(1., C["click1"])
    feet(1.35, C["dash1"], v=.09), b.add(slide(260, 900, .85), C["dash1"] - .85, .05), feet(C["dash1"], C["trip"])
    b.add(tick(), C["trip"], .5), b.add(slide(1100, 300, .42), C["trip"] + .02, .12), b.add(thud(1.), C["trip"] + .45, .5)
    click(C["click1"]), land(C["land1"]), wah(C["land1"] + .75, ((61, .22), (60, .22), (59, .60)))
    # two
    b.add(boing(300, .25), C["press2"], .12), play(TUNE, C["click2"] - 16 * Q, 8, until=C["choo"]), comp(C["click2"] - 12 * Q, (49, 53, 49, 53), until=C["choo"]), ticks(C["press2"] + .25, C["click2"])
    feet(C["dash2"] - .3, C["spot"]), b.add(noise(.22, 700, 4000, 8) * np.exp(-secs(.22) / .07), C["spot"], .22)
    for t, p, d in ((C["ah1"], 1.5, .45), (C["ah2"], 1.85, .62)):
        b.add(voice(((0, 260 * p), (1, 400 * p)), ((0, "a"), (1, "a")), d, breath=.2) * env(secs(d), d, .08, .05), t, .36, .1)
    d = .42
    u = secs(d)
    b.add(voice(((0, 950), (.2, 820), (1, 420)), ((0, "i"), (.25, "u"), (1, "u")), d, breath=.25) * np.exp(-u / .16) + .8 * noise(d, 1800, 11000, 9)[:len(u)] * np.exp(-u / .10), C["choo"], .62, .1)
    click(C["click2"]), land(C["land2"])
    for k in range(14):                                              # still arriving
        b.add(tick(k % 3 == 0), C["click2"] + .10 + .045 * k, .16, .6 * np.sin(k * 2.2))
    wah(C["land2"] + .6, ((66, .16), (60, .5)))
    # three
    b.add(boing(300, .25), C["press3"], .12), play(TUNE, C["click3"] - 12 * Q, 12, until=C["click3"]), comp(C["click3"] - 12 * Q, (49, 53, 49, 53), until=C["click3"]), ticks(C["press3"] + .25, C["click3"]), feet(C["press3"] + .1, C["spot3"])
    wah(C["more"], ((49, .16), (49, .12), (51, .18), (53, .16), (49, .34)), .30)
    for k in range(5):
        b.add(tuba(37 + k, .16), C["push"] + .24 * k, .26), b.add(slide(500 + 60 * k, 620 + 60 * k, .16), C["push"] + .24 * k + .08, .05)
    click(C["click3"]), land(C["land3"]), b.add(tuba(32, .75), C["land3"] + .6, .36)
    # enough
    play(PEAK, C["quarrel"], 24, MAD, 1.25, until=C["topple"]), comp(C["quarrel"], (44, 51, 44, 56 - 5), MAD, 1.2, until=C["topple"])
    r = np.random.default_rng(3)
    for k in range(17):                                              # everybody is right
        m = (52, 64, 70, 58, 74)[k % 5] + int(r.integers(-3, 4))
        d = .09 + .08 * r.random()
        b.add(voice(((0, hz(m)), (.5, hz(m + 4)), (1, hz(m - 2))), ((0, "aeiou"[k % 5]), (1, "aoeua"[k % 5])), d, breath=.03) * env(secs(d), d, .015, .03), C["quarrel"] + .1 + .115 * k, .17, .5 * np.sin(k * 1.9))
    b.add(slide(900, 260, .48), C["topple"], .13)
    b.add(thud(1.9), C["heap"], .62), b.add(cymbal(1.2, 6), C["heap"], .12)
    for k in range(5):
        b.add(thud(.4), C["heap"] + .07 + .06 * k, .24, .4 * np.sin(k * 2.))
    # oh, well

    def laugh(t, m, n, gap, v, pan, vow="a"):
        for k in range(n):
            d = gap * .62
            p = hz(m + 3 * np.exp(-k * .5) - .35 * k)
            b.add(voice(((0, p * 1.08), (1, p * .92)), ((0, vow), (1, vow)), d, breath=.12, seed=k + 2) * env(secs(d), d, .012, .05), t + gap * k, v * (1 - .5 * k / n), pan)
    laugh(C["giggle"], 80, 3, .11, .42, -.3, "i")
    for t in (C["laugh"], C["laugh"] + 1.25):
        laugh(t, 52, 7, .165, .44, .4), laugh(t + .12, 69, 7, .14, .23, -.4), laugh(t + .05, 64, 7, .155, .26, -.1), laugh(t + .3, 81, 7, .11, .14, -.2, "i"), laugh(t + .2, 40, 5, .22, .50, .1)
    play([(x - 0, m, d) for x, m, d in TUNE if x >= 12], C["laugh"], 12, Q, .55, until=C["bump"]), comp(C["laugh"], (49, 53, 49, 53), Q, .55, until=C["bump"])
    b.add(tick(True), C["bump"], .5), b.add(boing(170, .5), C["bump"] + .02, .28), b.add(slide(420, 520, .3), C["bump"] + .1, .05)
    click(C["click4"]), land(C["land4"])
    # the good one
    play([(24, 82, 1.5), (25.5, 80, .5), (26, 78, .5), (26.5, 77, .5), (27, 77, .5), (27.5, 75, .5), (28, 72, .5), (28.5, 70, .5)], C["land4"] + .5, 24, .36, 1., "box")
    play(TUNE[-8:], C["end"] - 1., 20, Q, .95), comp(C["end"] - .75, (49,), Q, .8, until=C["end"])
    for t, up in ((C["end"], 0), (C["last"], 12)):
        for n in (37, 49, 56, 61, 65, 68, 73):
            b.add(pluck(n + up * (n > 60)), t, .15), b.add(fiddle(n + up * (n > 60), .18), t, .035)
    b.add(glock(85), C["end"], .10), b.add(glock(92), C["last"], .10), b.add(tick(), C["last"] + .5, .3)
    return b
