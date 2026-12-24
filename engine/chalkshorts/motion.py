"""Time: everything is a function of film time, so any frame can be drawn on its own."""
import math

FPS = 12                                                             # drawings a second, shown at 24
sin, cos, pi = math.sin, math.cos, math.pi


def u(t, a, d):
    return min(1., max(0., (t - a) / d))


def ease(t, a, d):
    x = u(t, a, d)
    return x * x * (3 - 2 * x)


def pop(t, a, d=.25, o=2.6):
    """0 before a, then up past 1 and back to it."""
    x = u(t + .5 / FPS, a, d) - 1 if t >= a - .001 else -1
    return max(0., 1 + (o + 1) * x ** 3 + o * x ** 2)


def ring(t, a, f=3.2, d=5.):
    """A knock, dying away."""
    return math.exp(-d * (t - a)) * cos(2 * pi * f * (t - a)) if t >= a - .001 else 0.


def arc(t, a, d):
    return sin(pi * u(t, a, d)) if a <= t <= a + d else 0.


def look(x, y, tx, ty, flip=False, m=.42):
    d = math.hypot(tx - x, ty - y) + 1
    return ((x - tx if flip else tx - x) / d * m, (ty - y) / d * m)


def mix(a, b, q):
    return tuple(mix(x, y, q) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * q


def keys(t, *points):
    """Eased through (time, value) points; a value may be a tuple, such as a hand."""
    if t <= points[0][0]:
        return points[0][1]
    for (a, x), (b, y) in zip(points, points[1:]):
        if t < b:
            return mix(x, y, ease(t, a, b - a))
    return points[-1][1]
