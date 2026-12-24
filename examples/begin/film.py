"""Begin: what the mug says, and what Bear says. 12 s, on a photograph.

table.jpg is "Begin." from Unsplash, CC0, by way of Wikimedia Commons. scene.json has the outlines and the light; every place is in the photo's own pixels.
"""
from pathlib import Path
from score import CUE as C, LENGTH, score
from chalkshorts import WH, arc, cos, ease, keys, mix, nightcap, pi, pyjamas, ring, sign, sin, toon, u
from chalkshorts.photo import PhotoFilm, oval

X, Y = 1492, 1322                                                    # his feet, if there were a floor in there
LINE = 1041                                                          # where the coffee meets him
LEFT, RIGHT = (1312, 1062), (1716, 1052)                             # where his hands go on the rim


def bubbles(s, at, n=5, x=X):
    """Somebody is breathing down there."""
    def go(c):
        for i in range(n):
            q = (s.t - at - .13 * i) / .3
            if 0 <= q < 1:
                r = (7 + 5 * (i % 3)) * (.4 + .6 * q)
                c.oval(x + 34 * sin(2.4 * i), LINE + 6 - 5 * q, r * 1.2, r, .55, 3, ink=.05), c.oval(x + 34 * sin(2.4 * i) - r * .4, LINE + 3 - 5 * q, r * .3, r * .25, .95, 0)
    s.toon(go, s.mask("coffee"), tint=(.75, .55, .40))


def right_hand(t):
    """Up out of the coffee, on to the rim, across to the handle and back."""
    q = ease(t, C["arm2"] - .15, .15) * (1 - ease(t, C["sink"], .15))
    return mix(mix((X + 150, LINE - 110), RIGHT, q), (1886, 1150), arc(t, C["tag"] - .15, C["tink"] - C["tag"] + .45)), q


def tag(c, t):
    """On the handle, by its string; it swings when it is let go."""
    k = ease(t, C["tag"], C["tink"] - C["tag"])
    if k <= 0:
        return
    (hx, hy), _ = right_hand(t)
    x, y = mix((hx + 4, hy + 34), (1919, 1362), ease(t, C["tink"] - .2, .2))
    if k == 1:
        c.line([(1903, 1227), (1902, 1262), (1904, 1312), (1915, 1366)], 4, .10), c.line([(1930, 1213), (1938, 1256), (1936, 1306), (1922, 1366)], 4, .10)
    with c.at(x, y, mix(.5, 1, k), 5 + 9 * ring(t, C["tink"], 1.6, 2.2) + 40 * (1 - k)):
        c.shape([(-52, -16), (52, -16), (84, 16), (84, 150), (-84, 150), (-84, 16)], WH, 6), c.oval(0, 6, 9, 9, .3, 5)
        for word, dy in (("NOT", 56), ("YET.", 114)):
            sign(c, word, 0, dy, 44, 10, fit=130)


def f_all(s):
    t = s.t
    s.steam(1420, 985, .34 * (1 - .6 * ease(t, C["up"], .5) * (1 - ease(t, C["gone"], .5)))), s.steam(1590, 985, .26 * (1 - .6 * ease(t, C["up"], .5) * (1 - ease(t, C["gone"], .5))), 2.)
    coffee = s.mask("coffee")
    # how far under he is: only the bobble, then the eyes, then all of him that is coming
    deep = keys(t, (C["bobble"] - .05, 700), (C["bobble"] + .2, 392), (C["eyes"] - .25, 400), (C["eyes"], 118), (C["up"] - .15, 140), (C["up"] + .3, -14), (C["up"] + .5, 0), (C["sink"], 0), (C["gone"], 700),
                (C["bobble2"], 700), (C["bobble2"] + .25, 392)) + 4 * sin(2.2 * t)
    if deep < 695:
        s.dark(oval(X, LINE + 8, 190 if deep < 300 else 60, 20), .55, 8, coffee)
        rd = ease(t, C["down"], .3) * (1 - ease(t, C["us"], .2))     # he leans over to see what it says
        eye = "wide" if C["eyes"] <= t < C["up"] else "flat" if t < C["nod"] else "shut"
        look = keys(t, (C["eyes"] + .15, (-.4, .1)), (C["eyes"] + .3, (.42, .1)), (C["up"] + .4, (.3, .1)), (C["down"], (.3, .1)), (C["down"] + .15, (.10, .48)), (C["us"], (.10, .48)), (C["us"] + .12, (.02, .10)),
                    (C["tag"] - .1, (.02, .10)), (C["tag"], (.45, .3)), (C["tink"] + .25, (.45, .3)), (C["tink"] + .4, (.02, .10)))
        nod = 10 * arc(t, C["nod"], .4) + 16 * rd
        head = (6 * rd, nod, 9 * rd)
        flop = 1. if t < C["up"] or t > C["gone"] else keys(t, (C["up"], 1.), (C["up"] + .5, .0)) + .25 * abs(ring(t, C["up"] + .4, 1.6, 4))
        if t >= C["sink"]:
            flop = keys(t, (C["sink"], 0.), (C["gone"], .95))
        breath = 1 + .012 * sin(2.2 * t)
        keep = s.above(X, LINE, 150, 13)
        busy = arc(t, C["tag"] - .15, C["tink"] - C["tag"] + .45)
        for hand, on, a in ((RIGHT, C["arm2"], 1 - busy), (LEFT, C["arm1"], 1)):
            if on - .15 <= t < C["sink"] + .15:
                s.dark(oval(hand[0] + 4, hand[1] + 30, 34, 16), .30 * a * ease(t, on - .15, .15) * (1 - ease(t, C["sink"], .15)), 7)

        def far(c):
            (x, y), q = right_hand(t)
            if C["arm2"] - .15 <= t < C["sink"] + .15 and q > .05:
                c.hose((X + 98, Y - 288 + deep), (x, y), -34, 30, .88)
        s.toon(far)
        s.toon(lambda c: toon(c, "sleeper", X, Y + deep, 1., eye=eye, look=look, mouth="flat" if t < C["nod"] else "smile", armless=True, head=head, sy=breath, prop=lambda d: pyjamas(d, *head, flop=flop)), keep)

        def rings(c):
            g = (t * .8) % 1
            for r, a in ((1. + .3 * g, .75 * (1 - g)), (1.3 + .3 * g, .5 * (1 - g))):
                w = 158 if deep < 300 else 60
                c.line([(X + w * r * cos(.12 * pi + .076 * pi * i), LINE + .085 * w * r * sin(.12 * pi + .076 * pi * i)) for i in range(11)], 3.4, .3 + a * .6, False)
        s.toon(rings, coffee)

        def near(c):
            (x, y), q = right_hand(t)
            if C["arm2"] - .15 <= t < C["sink"] + .15 and q > .05:
                c.mitt(x, y, 1., 74, "grip", 1)
            q = ease(t, C["arm1"] - .15, .15) * (1 - ease(t, C["sink"], .15))
            if C["arm1"] - .15 <= t < C["sink"] + .15 and q > .05:
                x, y = mix((X - 150, LINE - 110), LEFT, q)
                c.hose((X - 84, Y - 290 + deep), (x, y), 40, 30, .88), c.mitt(x, y, 1., 106, "grip", -1)
        s.toon(lambda c: tag(c, t)), s.toon(near)
    else:
        s.toon(lambda c: tag(c, t))
    bubbles(s, C["blub"], 4), bubbles(s, C["gone"] - .1, 7)
    if t >= C["tink"]:
        s.dark([(1862, 1500), (2010, 1506), (2030, 1530), (1880, 1534)], .22, 16)
    s.camera(1 + .06 * ease(t, C["down"] - .5, 2.) * (1 - ease(t, C["sink"], .8)) + .10 * ease(t, C["gone"] + .2, 1.2), 1560, 1150)


film = PhotoFilm("begin", LENGTH, Path(__file__).with_name("scene.json"), [(0, "mug", f_all)], score)

if __name__ == "__main__":
    film.main()
