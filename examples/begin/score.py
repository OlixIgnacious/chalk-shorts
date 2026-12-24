"""Begin's score and its clock. The tune is our own: four plucked notes that try to get going, and cannot."""
import numpy as np
from chalkshorts.sound import *

LENGTH = 12.
CUE = dict(blub=.5, bobble=1.25, eyes=2.25, up=3., arm1=3.5, arm2=3.75, down=4.75, us=5.75, tag=6.5, tink=7., nod=7.75, sink=8.75, gone=9.5, bobble2=10.25, end=11.)
TRY = ((57, 0.), (60, .25), (64, .5), (69, .75))


def score():
    b, C = Band(LENGTH), CUE

    def tune(at, n=4, v=1.):
        for m, d in TRY[:n]:
            b.add(pluck(m), at + d, .30 * v, .1), b.add(marimba(m + 12), at + d, .12 * v, -.1)

    for k in range(3):
        b.add(glug(3 * k), C["blub"] + .2 * k, .35)
    b.add(glug(9), C["bobble"], .6), b.add(boing(220, .4), C["bobble"] + .05, .16)
    b.add(snore_in(.4, .7), C["bobble"] + .25, 1.), b.add(glock(81), C["eyes"], .10)
    tune(C["eyes"] + .1, 2)
    b.add(slide(300, 720, .5), C["up"], .09), b.add(noise(.5, 500, 3800, 5) * np.exp(-secs(.5) / .16), C["up"] + .05, .30)
    b.add(thud(.5), C["arm1"], .45, -.3), b.add(thud(.5), C["arm2"], .45, .3)
    tune(C["down"] - .75, 3, .8), b.add(tuba(45, .4), C["down"] + .25, .2)      # it stops where he reads the mug
    b.add(tuba(40, .5), C["us"], .22)
    b.add(slide(500, 900, .3), C["tag"], .06), b.add(bell(88), C["tink"], .16, .4), b.add(tick(), C["tink"], .5, .4)
    for m in (64, 60, 57):
        b.add(pluck(m), C["nod"] + (64 - m) * .06, .26)
    b.add(slide(620, 180, .7), C["sink"], .09)
    for k in range(4):
        b.add(glug(8 - 3 * k), C["gone"] + .13 * k, .5)
    b.add(glug(9), C["bobble2"], .5), b.add(boing(220, .4), C["bobble2"] + .05, .14)
    b.add(snore_out(.6, .8), C["bobble2"] + .3, 1.)
    b.add(pluck(45), C["end"], .3), b.add(marimba(57), C["end"], .14)
    return b
