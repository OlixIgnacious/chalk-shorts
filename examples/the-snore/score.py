"""The Snore's score and its clock.

Haydn, Symphony No. 94, the "Surprise", second movement (1791), and Brahms, Lullaby, Op. 49 No. 4 (1868), both long out of copyright, arranged here
for a small band and one bear. No recording is used.
"""
import numpy as np
from chalkshorts.sound import *

E = .27                                                              # an eighth; Haydn's bar is four
B = 4 * E
A0 = .4
BANG = A0 + 7 * B + 2 * E                                            # where Haydn put his
B0 = BANG + 2.3
C0 = B0 + 4 * B
D0 = C0 + 4.9
E0 = D0 + 5.0
F0 = E0 + 6.1
G0 = F0 + 6.2
H0 = G0 + 7.0
AGAIN = H0 + 5.7
Q = .52                                                              # a quarter of the lullaby; its bar is three
LUL = AGAIN + 2.3
GR = LUL + 7 * 3 * Q + 1.3
LENGTH = GR + 6.0
FPS = 8
N = int(LENGTH * FPS)
PAT, SHOT1 = C0 + B, C0 + 3 * B + 2 * E
BIG, SHOT2 = D0 + 1.35, D0 + 2.9
SIT, SHOT3, FELL = E0 + 1.5, E0 + 3.4, E0 + 5.1
EYES = dict(mouse=G0 + 1.9, hare=G0 + 2.8, hog=G0 + 3.25, fox=G0 + 3.7, whale=G0 + 4.6)
TICKLE = H0 + 2.7
# when, how big
SNORES = [(BANG, 1.0), (B0 + 6 * E, .8), (B0 + 14 * E, .9), (SHOT1, 1.0), (SHOT2, 1.15), (SHOT3, 1.5), (AGAIN, 1.25)] + [(LUL + 6 * Q * k, .36) for k in range(4)] + [(GR + .35, 1.1), (GR + 3.1, 1.2)]
DIN, DOUT = .95, 1.05
C, D_, E_, F, FS, G, A_, BB = 72, 74, 76, 77, 78, 79, 81, 71
HAYDN = [[C, C, E_, E_], [G, G, E_, 0], [F, F, D_, D_], [BB, BB, 67, 0], [C, C, E_, E_], [G, G, E_, 0], [C, C, FS, FS], [G, 0, 0, 0]]
BASS = [48, 48, 50, 43, 48, 48, 50, 43]
BRAHMS = [(-1, [(E_, .5), (E_, .5)]), (0, [(G, 2), (E_, .5), (E_, .5)]), (3, [(G, 2), (E_, .5), (G, .5)]), (6, [(84, 1), (83, 1.5), (A_, .5)]), (9, [(A_, 1), (G, 1), (D_, .5), (E_, .5)]),
          (12, [(F, 1), (D_, 1), (D_, .5), (E_, .5)]), (15, [(F, 2), (D_, .5), (F, .5)]), (18, [(83, .5), (A_, .5), (G, 1), (83, 1)]), (21, [(84, 3)])]
CH, G7 = (48, 60, 64, 67), (43, 59, 62, 65)


def score():
    b = Band(LENGTH)

    def haydn(t0, bars, v=.4, voices=(pluck,), up=0, stop=99):
        for i, k in enumerate(bars):
            t = t0 + i * B
            b.add(pluck(BASS[k] + min(0, up)), t, v * .8, -.2), b.add(pluck(BASS[k] + 12), t + 2 * E, v * .45, -.2)
            for j, n in enumerate(HAYDN[k]):
                if n and i * 4 + j < stop:
                    for voice in voices:
                        b.add(voice(n + up), t + j * E, v * (.9 if j % 2 == 0 else .7), .1)
    both = (pluck, lambda n: .6 * marimba(n))
    haydn(A0, range(8), .19, both)
    for n in (43, 55, 59, 62, 67, 71, 74, 79, 83):                   # the surprise
        b.add(pluck(n), BANG, .42, .1 * (n % 3 - 1)), b.add(marimba(n), BANG, .22)
    haydn(B0, (0, 1, 2, 3), .34, both)
    haydn(C0, (4, 5, 6), .34, both), haydn(D0, (0, 1), .36, both, -2), haydn(E0, (0,), .38, both, -5)
    for t in (PAT, BIG):
        b.add(thud(.35 if t == PAT else .7), t)
    b.add(thud(1.5), SIT), b.add(thud(1.7), FELL), b.add(thud(.5), SHOT1 + 1.75)
    for k in range(3):
        b.add(tick(k % 2 == 1), SIT + .55 + .5 * k, .16, .4)
    haydn(F0 + 1.2, (0, 1, 2, 3), .22, (glock,), 0)
    for k in range(8):                                               # the clock, which nobody had ever noticed
        b.add(tick(k % 2 == 1), G0 + .1 + .9 * k, .20, .4)
    for i, t in enumerate(EYES.values()):
        b.add(marimba((79, 76, 74, 72, 55)[i]), t, .16, .1)
    haydn(H0 + .2, (0, 1), .26, both, -12)
    for k in range(15):
        b.add(glock(91 + (k % 2) * 2), TICKLE + .125 * k, .035 + .002 * k, .2)
    for t, v in ((AGAIN - 1.0, .16), (AGAIN - .5, .22)):             # sniff
        b.add(snore_in(v, .28), t)
    for at_, notes in BRAHMS:
        t = LUL + at_ * Q
        for n, d in notes:
            b.add(glock(n + 12), t, .16, .15), b.add(marimba(n), t, .24, .05)
            t += d * Q
    for k, ch in enumerate((CH, CH, CH, CH, G7, G7, G7, CH)):
        t = LUL + 3 * Q * k
        b.add(pluck(ch[0]), t, .34, -.2)
        for j in (1, 2):
            for n in ch[1:]:
                b.add(pluck(n), t + j * Q, .10, .1)
    for k in range(3):
        b.add(tick(k % 2 == 1), GR + 1.75 + .45 * k, .16, .4)
    for n, t in ((67, 0), (67, E), (72, 2 * E)):
        b.add(pluck(n), GR + 5.0 + t, .4), b.add(marimba(n), GR + 5.0 + t, .25)
    y = b.room(.13)
    s = Band(LENGTH)
    for t, v in SNORES:
        s.add(snore_in(v), t, .95), s.add(snore_out(min(v, 1.2)), t + DIN + .02, .9)
        if v > .7:
            s.add(thud(.55 * v), t)
    if True:                                                         # the last ones have company
        for t, v in SNORES[-2:]:
            for k, (p, d) in enumerate(((.12, .8), (.25, .7))):
                z = snore_in(.35, d)
                s.add(z[::2] if k else z, t + p, .8, .5 - k)
    y += s.room(.10)
    y = y[:int(N / FPS * SR)]
    r = np.random.default_rng(4).standard_normal((len(y), 2))        # night air
    k = np.hanning(420)
    air = np.stack([np.convolve(r[:, c], k / k.sum(), "same") for c in (0, 1)], 1)
    y += air / air.std() * .0035
    return y
