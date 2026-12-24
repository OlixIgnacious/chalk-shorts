"""A small band made from sine waves, effects, voices, and the master. Each returns a mono array; put it on a Band.

Notes are MIDI numbers, times are seconds."""
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
hz = lambda m: 440 * 2 ** ((m - 69) / 12) * 2 ** (-5 / 1200)         # five cents flat, like the orchestra it hands over to


def secs(d):
    return np.arange(int(d * SR)) / SR


def partials(f, parts, d):
    t = secs(d)
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / tau) for k, a, tau in parts if f * k < 18000)
    return y * np.minimum(1, t / .002)


def marimba(m):
    f = hz(m)
    q = .40 * (440 / f) ** .45
    return partials(f, ((1, 1, q), (3.93, .30, q / 5), (9.6, .10, q / 14)), 1.6)


def pluck(m):
    return partials(hz(m), [(n, .9 / n ** 1.35, .30 / n ** .55) for n in range(1, 9)], 1.2)


def glock(m):
    return partials(hz(m), ((1, 1, 1.0), (2.76, .35, .35), (5.4, .16, .12)), 2.6)


def tick(low=False):
    f = 820 if low else 1120
    return partials(f, ((1, 1, .017), (1.58, .5, .011), (2.9, .2, .006)), .2)


def bell(m):
    return partials(hz(m), ((.5, .5, 4.2), (1, 1, 3.4), (1.19, .55, 2.6), (1.5, .35, 2.0), (2, .5, 1.6), (2.74, .3, .9), (3.76, .18, .5), (5.1, .1, .25)), 7)


def snore_in(size=1., d=.95):
    """Hrrrronk: a low buzz, fluttering, through a throat."""
    t = secs(d)
    r = np.random.default_rng(7)
    f = 66 + 26 * (t / d) + 3 * np.sin(2 * np.pi * 5 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    mouth = lambda q: 1.0 * np.exp(-((q - 340) / 150) ** 2) + .75 * np.exp(-((q - 820) / 230) ** 2) + .35 * np.exp(-((q - 1700) / 420) ** 2) + .35 * np.exp(-((q - 110) / 80) ** 2)
    y = sum(mouth(80 * k) * np.sin(k * ph + 1.3 * k * k) for k in range(1, 30))
    n = np.convolve(r.standard_normal(len(t)), np.hanning(38), "same") / 3
    fl = np.cumsum(23 + 9 * t / d) / SR
    flutter = .25 + .75 * np.maximum(0, np.cos(2 * np.pi * fl)) ** .7
    env = np.minimum(1, t / .035) * np.minimum(1, (d - t) / .10) * (.65 + .35 * t / d)
    return size * .34 * (y + .5 * n) * flutter * env


def snore_out(size=1., d=1.05):
    """Wheeeew: a whistle sliding down, on a lot of air."""
    t = secs(d)
    f = 1180 * (.50 ** (t / d)) * (1 + .018 * np.sin(2 * np.pi * 7 * t))
    air = np.convolve(np.random.default_rng(8).standard_normal(len(t)), np.hanning(14), "same") / 4
    env = np.minimum(1, t / .10) * np.minimum(1, (d - t) / .30)
    return size * (.17 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .10 * air) * env


class Band:
    def __init__(self, seconds):
        self.y = np.zeros((int(seconds * SR) + SR * 8, 2))

    def add(self, sound, at, vol=1., pan=0.):
        i = int(round(at * SR))
        self.y[i:i + len(sound)] += (sound * vol)[:, None] * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])

    def room(self, wet=.16, tail=.55):
        """A small wooden room round everything."""
        r = np.random.default_rng(1)
        t = secs(1.4)
        ir = r.standard_normal((len(t), 2)) * np.exp(-t / (tail / 3))[:, None]
        ir[:int(.008 * SR)] = 0
        ir -= np.apply_along_axis(lambda v: np.convolve(v, np.ones(160) / 160, "same"), 0, ir)      # no rumble
        ir /= np.sqrt((ir ** 2).sum(0))
        n = 1 << int(np.ceil(np.log2(len(self.y) + len(ir))))
        w = np.fft.irfft(np.fft.rfft(self.y, n, axis=0) * np.fft.rfft(ir, n, axis=0), n, axis=0)[:len(self.y)]
        return self.y + wet * w


# ---------- more players, and effects ----------
def env(t, d, a, r):
    return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)


def fiddle(m, d=.32, sour=0.):
    t = secs(d + .08)
    f = hz(m) * 2 ** (sour / 1200)
    ph = 2 * np.pi * f * t + (.045 * f / 5.8) * np.sin(2 * np.pi * 5.8 * t) * np.clip((t - .10) / .12, 0, 1) * .55
    y = sum((1 / n ** 1.05) * (1.5 if 1800 < n * f < 3400 else 1) * np.sin(n * ph) for n in range(1, 15) if n * f < 9000)
    return .42 * y * env(t, d + .08, .028, .08)


def tuba(m, d=.26):
    t = secs(d + .07)
    f = hz(m) * (1 - .05 * np.exp(-t / .018))
    ph = 2 * np.pi * np.cumsum(f) / SR
    b = np.minimum(1, t / .05)
    y = sum(a * b ** (n * .5) * np.sin(n * ph) for n, a in ((1, 1), (2, .75), (3, .5), (4, .30), (5, .17), (6, .09)))
    return .55 * y * env(t, d + .07, .014, .07)


def plink(m=93):
    """A triangle, near enough in tune."""
    return partials(hz(m), ((1, 1, 1.1), (1.52, .25, .5), (2.41, .5, .7), (3.63, .3, .4), (5.0, .12, .2)), 2.4)


def noise(d, lo, hi, seed=1):
    x = np.random.default_rng(seed).standard_normal(int(d * SR))
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def cymbal(d=1.6, seed=3):
    t = secs(d)
    return noise(d, 3200, 15000, seed)[:len(t)] * (np.exp(-t / .35) + .8 * np.exp(-t / .03)) * .9


def slide(f0, f1, d, vib=.012, bend=1.):
    """Slide whistle."""
    t = secs(d)
    u = (t / d) ** bend
    f = f0 * (f1 / f0) ** u * (1 + vib * np.sin(2 * np.pi * 7.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (.8 * np.sin(ph) + .12 * np.sin(2 * ph) + .05 * np.sin(3 * ph)) * env(t, d, .03, .06)


def hic(size=1., top=57, seed=1):
    """A gulp of air slammed shut. Two parts: the squeak up to a note, then the lid."""
    d = .17 if size > .5 else .11
    t = secs(d)
    f1 = hz(top)
    f = f1 * (.42 + .58 * np.clip(t / (d * .62), 0, 1) ** .7)
    ph = 2 * np.pi * np.cumsum(f) / SR
    mouth = lambda q: np.exp(-((q - 520) / 260) ** 2) + .8 * np.exp(-((q - 1350) / 380) ** 2) + .3 * np.exp(-((q - 2700) / 600) ** 2) + .10
    y = sum(mouth(n * f1) * np.sin(n * ph) for n in range(1, 30) if n * f1 < 9000)
    y = y / np.abs(y).max() * np.minimum(1, t / .012) * np.clip((d - t) / .010, 0, 1)
    air = noise(d, 900, 5000, seed)[:len(t)] * (t / d) * .22
    lid = np.zeros(int(.22 * SR))
    u = secs(.22)
    lid += np.sin(2 * np.pi * (95 * u + 4 * np.exp(-u / .02))) * np.exp(-u / .05) * (1.1 if size > .5 else .15)
    out = np.zeros(int((d + .22) * SR) + 2)
    out[:len(t)] += y + air
    out[len(t):len(t) + len(lid)] += lid
    return out * size


def boing(f=110, d=.7):
    t = secs(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(2 * np.pi * (9 + 8 * t / d) * t))) / SR
    return sum(np.sin(n * ph) * a for n, a in ((1, 1), (3, .5), (5, .45), (8, .25))) * np.exp(-t / .22) * np.minimum(1, t / .004) * .5


def thud(size=1.):
    t = secs(.9)
    r = np.convolve(np.random.default_rng(2).standard_normal(len(t)), np.ones(40) / 40, "same") * 6
    return size * (np.sin(2 * np.pi * (62 * t + 5 * np.exp(-t / .03))) * np.exp(-t / .16) * 1.1 + np.sin(2 * np.pi * 148 * t) * np.exp(-t / .06) * .5 + r * np.exp(-t / .035) * .5)


def glug(k):
    t = secs(.10)
    f = 260 * 2 ** (k / 12) * (1 + .9 * (t / .10) ** 2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .10) ** .7 * .6


def crowd(d, seed=5, claps=95):
    """A small house, very pleased."""
    r = np.random.default_rng(seed)
    y = np.zeros(int(d * SR) + SR)
    c = [noise(.03, lo, lo * 2.6, 40 + i)[:int(.03 * SR)] * np.exp(-secs(.03) / .006) for i, lo in enumerate((700, 950, 1250, 1600))]
    for _ in range(int(claps * d)):
        i = int(r.random() * d * SR)
        s = c[r.integers(4)]
        y[i:i + len(s)] += s * (.5 + r.random())
    for k in range(5):                                               # somebody whoops
        w = slide(330 + 90 * k, 620 + 120 * k, .5 + .1 * k, .02) * .16
        i = int((.05 + .8 * r.random()) * (d - 1) * SR)
        y[i:i + len(w)] += w
    t = np.arange(len(y)) / SR
    return y * np.minimum(1, t / .12) * np.clip((d - t) / (d * .55), 0, 1)


def master(y, LENGTH, path, loop=False):
    """An old print has an old soundtrack; then to -15.5 LUFS. Shared by every rubber-hose film."""
    n = np.random.default_rng(9)
    y = sosfilt(butter(2, [70, 9000], "bandpass", fs=SR, output="sos"), y, axis=0)
    mid = y.mean(1, keepdims=True)
    y = mid + .55 * (y - mid)
    hiss = noise(LENGTH + .1, 500, 6500, 30)[:len(y)]
    dust = np.zeros(len(y))
    dust[n.integers(0, len(y), int(LENGTH * 5))] = n.standard_normal(int(LENGTH * 5))
    dust = sosfilt(butter(2, [900, 5200], "bandpass", fs=SR, output="sos"), dust)
    peak = np.abs(y).max()
    y = y + (peak * (.0022 * hiss / hiss.std() + .035 * dust / np.abs(dust).max()))[:, None]
    t = np.arange(len(y)) / SR
    if not loop:
        y *= (np.minimum(1, t / .05) * np.clip((LENGTH - t) / .5, 0, 1))[:, None]
    y /= np.abs(y).max()
    raw = ["-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-"]
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *raw, "-af", "ebur128", "-f", "null", "-"], input=y.tobytes(), capture_output=True).stderr.decode()
    gain = -15.5 - float([l for l in probe.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *raw, "-af", f"volume={gain}dB,alimiter=limit=0.82:attack=3:release=90:level=false", str(path)], input=y.tobytes(), check=True)
    print(f"{LENGTH:.2f} s, gain {gain:.1f} dB")


# ---------- a band from the bazaar ----------
_pitch = lambda m: 440 * 2 ** ((m - 69) / 12)
band = lambda y, lo, hi: sosfilt(butter(2, (lo, hi), "band", fs=SR, output="sos"), y)
_air, _air2 = np.random.default_rng(5), np.random.default_rng(8)


def fresh():
    """Call this first in a score that uses the players below: their breath is noise, and this makes it the same noise every time."""
    global _air, _air2
    _air, _air2 = np.random.default_rng(5), np.random.default_rng(8)


def tanpura(m, d=4.5):
    t = secs(d); f = _pitch(m); return sum(np.sin(2 * np.pi * f * k * t * (1 + 2e-5 * k * k)) * np.exp(-t / (2.6 / k ** .35)) * (.35 + .65 * np.exp(-((t * 5 - k * .55) ** 2) / 9)) / k ** .62 for k in range(1, 19)) * np.minimum(1, t / .012) * np.minimum(1, (d - t) / .4) / 4
def santoor(m): return pluck(m) * .7 + glock(m)[:len(pluck(m))] * .22
def na(v=1.): t = secs(.5); return v * (sum(a * np.sin(2 * np.pi * _pitch(62) * k * t) * np.exp(-t / u) for k, a, u in ((1, .25, .05), (2, 1, .16), (3, .55, .10), (4, .25, .06))) + .5 * band(_air.standard_normal(len(t)), 2000, 7000) * np.exp(-t / .006))
def ge(v=1.): t = secs(.7); f = 78 + 40 * np.exp(-((t - .09) / .07) ** 2) + 30 * np.exp(-t / .012); return v * 1.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .2) * np.minimum(1, t / .002)
def te(v=1.): t = secs(.12); return v * .7 * band(_air.standard_normal(len(t)), 500, 2600) * np.exp(-t / .018)
def dhol(v=1.): t = secs(.6); return v * (1.7 * np.sin(2 * np.pi * np.cumsum(58 + 70 * np.exp(-t / .03)) / SR) * np.exp(-t / .16) + .35 * band(_air.standard_normal(len(t)), 300, 1800) * np.exp(-t / .025))
def manjira(v=1.): t = secs(1.4); return v * sum(np.sin(2 * np.pi * f * t) * np.exp(-t / u) for f, u in ((3150, .5), (3172, .5), (5230, .3), (7410, .2))) / 4
def rise(d, lo, hi, p=2.): t = secs(d); return band(_air.standard_normal(len(t)), lo, hi) * (t / d) ** p * np.minimum(1, (d - t) / .02)
def harm(m, d, v=1., low=False):
    """A harmonium reed pair: buzzy, a little out with itself, breathing with the bellows."""
    t = secs(d + .06); f = _pitch(m); y = sum(np.sin(2 * np.pi * f * q * k * t + k * k) * g / k ** (.75 if k % 2 else 1.05) for q, g in ((1, 1), (1.0035, .8), (2.002, .35)) for k in range(1, 15) if f * q * k < 7500)
    return v * .3 * y * np.minimum(1, t / .018) * np.minimum(1, (d + .06 - t) / .05) * (1 + .08 * np.sin(2 * np.pi * 5.3 * t))
def bend(pts, d, v=1.):
    """One reed pushed from note to note."""
    t = secs(d); f = _pitch(np.interp(t / d, *zip(*pts))); ph = 2 * np.pi * np.cumsum(f) / SR; return v * .4 * sum(np.sin(k * ph) / k ** .8 for k in range(1, 12)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .06)
def tin(m=74, v=1.): t = secs(.7); return v * sum(a * np.sin(2 * np.pi * _pitch(m) * k * t) * np.exp(-t / u) for k, a, u in ((1, 1, .26), (2, .5, .13), (3, .25, .07)))
def whistle(d=1.1): t = secs(d); w = 1 - .10 * np.exp(-t / .06); return (sum(np.sin(2 * np.pi * np.cumsum(f * w) / SR) for f in (622, 740, 932)) / 3 + .22 * band(_air2.standard_normal(len(t)), 900, 5000)) * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .16)
def chuff(v=1.): t = secs(.2); return v * band(_air2.standard_normal(len(t)), 500, 3800) * np.exp(-t / .045) * np.minimum(1, t / .006)
def crackle(v=1.): t = secs(.34); g = np.maximum(0, _air2.standard_normal(len(t) // 240 + 2)).repeat(240)[:len(t)]; return v * band(_air2.standard_normal(len(t)), 1600, 9000) * (.3 + g) * np.exp(-t / .12)
def slap(v=1.): t = secs(.22); return v * (band(_air2.standard_normal(len(t)), 700, 6000) * np.exp(-t / .022) * 1.6 + np.sin(2 * np.pi * np.cumsum(90 + 120 * np.exp(-t / .02)) / SR) * np.exp(-t / .07))
def water(d): t = secs(d); return (band(_air2.standard_normal(len(t)), 700, 7000) + .8 * band(_air2.standard_normal(len(t)), 180, 600)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .3) * (1 + .25 * np.sin(2 * np.pi * 17 * t))
def muffle(y): return band(y, 60, 620) * 1.7


# ---------- voices ----------
VOWEL = dict(i=(300, 2250, 2950), e=(500, 1800, 2500), a=(760, 1200, 2500), o=(480, 900, 2400), u=(330, 850, 2250))


def voice(f, path, d, rough=0., breath=.05, seed=3):
    """Sung through a mouth that changes shape. f and path are (time 0..1, value) points."""
    t = secs(d)
    x = t / d
    F = np.interp(x, *zip(*f)) * (1 + .012 * np.sin(2 * np.pi * 6 * t))
    if rough:
        F = F * (1 + rough * np.convolve(np.random.default_rng(seed).standard_normal(len(t)), np.hanning(500) / 90, "same"))
    ph = 2 * np.pi * np.cumsum(F) / SR
    fm = [np.interp(x, [p for p, _ in path], [VOWEL[v][k] for _, v in path]) for k in range(3)]
    y = np.zeros(len(t))
    for n in range(1, 34):
        q = n * F
        if q.min() > 7000:
            break
        g = sum(a * np.exp(-((q - m) / w) ** 2) for m, a, w in zip(fm, (1., .75, .4), (150, 210, 320))) + .025
        y += g * np.sin(n * ph) * (q < 7600)
    y += breath * 4 * noise(d, 500, 5500, seed)[:len(t)]
    if rough:
        y *= .62 + .38 * np.sin(2 * np.pi * np.cumsum(31 + 9 * np.sin(5 * t)) / SR)
    return y / np.abs(y).max()


def far(y, wet=.5):
    """Three hills away: thin, and it comes back."""
    y = sosfilt(butter(2, [420, 3000], "bandpass", fs=SR, output="sos"), y)
    out = np.zeros(len(y) + int(2.2 * SR))
    for k, (at, v) in enumerate(((0, 1), (.42, wet), (.86, wet * .55), (1.32, wet * .28), (1.8, wet * .13))):
        i = int(at * SR)
        z = y if not k else sosfilt(butter(1, 2600 - 420 * k, "lowpass", fs=SR, output="sos"), y)
        out[i:i + len(z)] += z * v
    return out


def key(m, d=1.6):
    """A kitchen piano, not lately tuned."""
    f = hz(m)
    t = secs(d)
    y = sum(a * np.sin(2 * np.pi * f * n * (1 + .0005 * n * n) * c * t) * np.exp(-t * (1.5 + .75 * n)) for c in (1., 1.0032) for n, a in ((1, 1), (2, .55), (3, .32), (4, .20), (5, .12), (6, .07)) if n * f < 9000)
    return .5 * y * np.minimum(1, t / .003) * np.clip((d - t) / .1, 0, 1)


def splat():
    t = secs(.55)
    return noise(.55, 180, 2600, 4)[:len(t)] * (np.exp(-t / .035) + .32 * np.exp(-((t - .10) / .05) ** 2)) * 1.3 + .8 * np.sin(2 * np.pi * (90 * t + 3 * np.exp(-t / .03))) * np.exp(-t / .09)


def hinge(up=True):
    t = secs(.42)
    f = np.interp(t, [0, .2, .42], [520, 760, 690] if up else [700, 600, 430])
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * 43 * t)) * env(t, .42, .04, .1)


def level(y, path, loop=False, lufs=-16):
    """The master for paper: nothing old about it, only a fade at the end and an even loudness."""
    if not loop:
        n = int(.4 * SR)
        y[-n:] *= np.linspace(1, 0, n)[:, None]
    y = y / np.abs(y).max()
    raw = ["-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-"]
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *raw, "-af", "ebur128", "-f", "null", "-"], input=y.tobytes(), capture_output=True).stderr.decode()
    gain = lufs - float([l for l in probe.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *raw, "-af", f"volume={gain}dB,alimiter=limit=0.82:attack=3:release=90:level=false", str(path)], input=y.tobytes(), check=True)
    print(f"{len(y) / SR:.2f} s, gain {gain:.1f} dB")
