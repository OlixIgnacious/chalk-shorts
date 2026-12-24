"""The Matchbox Tiger's score and its clock: harmonium, tabla, manjira and the noises. Our own tune, no recording.

120 beats a minute: a beat is half a second, and every cue sits on one or on its half. The leap is a tihai, one phrase three times, landing on the hug.
"""
import numpy as np
from chalkshorts.sound import *

END = 33.
CUE = dict(pose=0, sniff=1, lick=1.5, shelf=2.5, glow=3, reach=4.5, cross=5.25, meet=6.5, spray=7.25, lift=8.5, fly=9, land=10, behind=10.75, whistle=11.25, loom=12, jump=12.5, tip1=14, tip2=14.75, star=15.75,
    wake=16.5, sweat=17.25, phew=18, dive=18.5, nose=19.5, burst=20.5, leap=21, late=22, line=23, yellow=23.5, red=24, hand=25, grab=25.75, gone=26.75, empty=27.5, tache=28.5, pocket=29.5, bite=30.25, paper=31, end=32, again=32.375)

A = [(0, 62, .5), (.5, 69, .25), (.75, 69, .25), (1, 71, .25), (1.25, 69, .25), (1.5, 67, .25), (1.75, 66, .25)]; B = [(0, 67, .5), (.5, 66, .25), (.75, 64, .25), (1, 62, .5)]       # his strut, and its answer
def score():
    fresh()
    b, C = Band(END), CUE
    def tune(p, at, v=.2, up=0, until=99, f=lambda y: y, pan=-.15):
        for s, m, d in p:
            if at + s < until - .01: b.add(f(harm(m + up, d * .9)), at + s, v, pan)
    def theka(a, z, v=.24, f=lambda y: y):                                                                                                     # keherwa, eight quavers to the bar
        for k in range(int(round((z - a) / .25))):
            for g, w, p in {0: ((ge, 1, -.2), (na, 1, .2)), 1: ((ge, .5, -.2),), 2: ((na, .9, .2),), 3: ((te, .8, .1),), 4: ((na, .8, .2),), 5: ((te, .6, .1),), 6: ((ge, .8, -.2), (na, .6, .2)), 7: ((na, .8, .2),)}[k % 8]: b.add(f(g(w)), a + k * .25, v, p)
            if k % 4 == 0: b.add(manjira(), a + k * .25, .07, .5)
    def dha(t, v=.4): b.add(ge(), t, v, -.2), b.add(na(), t, v * .9, .2)
    # the portrait: he struts, stops, smells it
    tune(A[:4], 0, .36), theka(0, 1, .34), dha(0, .5); b.add(bend(((0, 66), (.4, 66), (1, 71)), .42), C["sniff"], .26); b.add(bend(((0, 69), (.5, 78), (1, 76)), .8), C["lick"], .28); b.add(tin(74), C["lick"], .18)
    dha(C["shelf"], .3)
    for i, m in enumerate((62, 69, 74, 78, 81, 86)): b.add(glock(m + 12), C["glow"] + .06 * i, .09, -.4 + .16 * i); b.add(harm(m, 1.35) * np.linspace(1, .5, len(harm(m, 1.35))), C["glow"], .075)
    b.add(tanpura(50), C["glow"], .22)
    tune(A, C["reach"], .30, until=C["meet"]), theka(C["reach"], C["meet"]); b.add(boing(240, .3), C["cross"], .12)
    # the elephant
    b.add(harm(38, .5), C["meet"], .34, .3), b.add(harm(37, .22), C["meet"] + .52, .30, .3); dha(C["meet"], .26)
    b.add(water(1.15), C["spray"], .50, .1), b.add(slap(), C["spray"], .4), b.add(bend(((0, 81), (1, 57)), .9), C["spray"], .10)
    for i in range(3): b.add(glug(.8) if i % 2 else tick(), C["spray"] + .75 + .16 * i, .10)
    run = [62 + 12 * o + p for o in range(2) for p in (0, 2, 4, 5, 7, 9, 10)]
    b.add(water(1.3), C["lift"], .28); [(b.add(harm(run[i], .11), C["lift"] + i * .107, .17, -.4 + .06 * i), b.add(te() if i % 2 else na(.7), C["lift"] + i * .107, .20, .2)) for i in range(14)]
    # the train
    b.add(thud(1.1), C["land"], .45); dha(C["land"], .3); tune([(.25, 71, .25), (.5, 69, .22)], C["land"], .15)
    t, g = C["land"] + .5, .25                                                                                                               # chuk-chuk, quicker and quicker
    while t < C["jump"] - .04: b.add(chuff(), t, .20 + .10 * (t - 10.5), .2), b.add(dhol(.7), t, .10 + .06 * (t - 10.5)); t += g; g = .25 if t < C["behind"] else .125 if t < C["loom"] else .0625
    b.add(whistle(), C["whistle"], .62, .1); [b.add(harm(74 + (i % 4), .06), C["whistle"] + .25 + i * .0625, .13, .3 * (-1) ** i) for i in range(16)]
    dha(C["jump"], .42), b.add(slide(300, 1300, .5), C["jump"], .10), b.add(rise(.9, 300, 3000, 1.2), C["jump"], .10); b.add(bell(62), 13.5, .10); [b.add(glock(m), 13.25 + .125 * i, .06, .5 - .3 * i) for i, m in enumerate((93, 90, 86, 81))]
    # the moon
    for i, m in enumerate((62, 66, 69, 66, 62, 66, 71)): b.add(santoor(m), C["tip1"] + .25 * i, .20, -.4 + .1 * i), b.add(te(), C["tip1"] + .25 * i, .07)
    b.add(snore_in(.8, .7), 14.05, .22, .4), b.add(snore_out(.8, .7), 14.8, .30, .4)
    b.add(bell(86), C["star"], .17), b.add(glock(98), C["star"], .22); b.add(ge(1.2), C["wake"], .42), b.add(bend(((0, 45), (.3, 45), (1, 50)), .6), C["wake"], .22, .3)
    [b.add(tick(k % 2 == 1), 17. + .25 * k, .22, .3) for k in range(4)]; b.add(bend(((0, 74), (1, 73)), .2), C["sweat"], .06); tune([(0, 67, .12), (.125, 66, .12), (.25, 62, .2)], C["phew"], .16), b.add(tin(62), C["phew"] + .25, .2)
    # the fish: his own strut, heard through water
    b.add(slap(), C["dive"], .30), b.add(muffle(water(.5)), C["dive"], .35); tune(A, C["dive"], .26, 0, C["burst"], muffle), theka(C["dive"], C["burst"], .21, muffle)
    for x, s in ((18.9, .7), (19.25, 1.), (19.5, .6), (19.95, .9), (20.2, .7)): b.add(glug(s), x, .17, .3 * (-1) ** int(x * 10))
    [b.add(glug(1.3 - .1 * i), C["burst"] + .07 * i, .24, -.3 + .1 * i) for i in range(6)]
    # tihai: five strokes, a breath, three times; the last stroke is the hug
    for r in range(3):
        for j in range(5):
            x = C["leap"] + (r * 6 + j) * .125; last = j == 4; b.add(na(), x, .30 + .05 * r + .1 * last, .2); (j in (0, 2, 4)) and b.add(ge(), x, .26 + .05 * r + .12 * last, -.2); b.add(harm((62, 66, 69, 72, 74)[j] + (0, 2, 12)[r], .2 if last else .1), x, .17 + .02 * r)
            if last: b.add(manjira(), x, .14, .4)
    b.add(rise(2., 500, 6000, 2.), C["leap"], .12)
    # the hug in three prints: line, yellow, red
    b.add(tick(), C["line"], .5); b.add(harm(74, .42), C["line"], .08)
    b.add(slap(), C["yellow"], .55), [b.add(harm(m, .42), C["yellow"], .09) for m in (66, 74)]; b.add(slap(1.2), C["red"], .62), dha(C["red"], .36), [b.add(harm(m, .9), C["red"], .085) for m in (50, 62, 66, 69, 74)]; [b.add(glock(m), C["red"] + .125 * i, .08, .1 * i) for i, m in enumerate((86, 90, 93, 98))]
    # the hand
    b.add(ge(1.2), C["hand"], .44), b.add(harm(38, .65), C["hand"], .22), b.add(harm(39, .65), C["hand"], .12); b.add(slap(), C["grab"], .4), b.add(bend(((0, 81), (.2, 88), (1, 85)), .3), C["grab"] + .04, .12); b.add(slide(320, 1500, .9), C["grab"] + .3, .10), b.add(crackle(.8), C["grab"] + .1, .2)
    b.add(tick(True), C["gone"], .35); b.add(bend(((0, 69), (1, 62)), .5), C["gone"] + .12, .07)
    # someone else's strut, two octaves down and pleased with itself
    dha(C["empty"], .3); tune([(s, m, d) for s, m, d in A if s < 1], C["empty"], .42, -24, pan=.2), theka(C["empty"], C["tache"], .2); tune(B[1:], C["tache"] - .5, .46, -24, pan=.2); dha(C["tache"], .36), b.add(manjira(1.3), C["tache"], .24); b.add(boing(150, .35), C["tache"], .10)
    # the pocket
    tune([(0, 74, .25), (.25, 71, .2), (.5, 69, .2)], C["pocket"], .13), b.add(tin(62), C["pocket"], .16); b.add(crackle(1.4), C["bite"], .62); [b.add(crackle(.7), C["bite"] + x, .30) for x in (.25, .45)]
    b.add(bend(((0, 69), (.4, 69), (.55, 66), (1, 62)), .55), C["paper"] + .04, .30)                                                          # "kaagaz" (paper): the harmonium says it
    b.add(crackle(1.4), C["again"], .5)
    dha(C["end"], .42), b.add(na(), C["end"] + .25, .3), dha(C["end"] + .375, .5), b.add(manjira(1.3), C["end"] + .375, .22), [b.add(harm(m, .16), C["end"] + .375, .08) for m in (50, 62, 66, 69, 74)]
    return b
