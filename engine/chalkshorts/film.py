"""The old-film print, and a Film: shots in time order, a score, and everything that turns them into pictures, a sheet or a video."""
import base64
import io
import math
import os
import subprocess
import sys
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from .canvas import FONT, Canvas
from .motion import FPS, sin

W, H = 1080, 1920
STORE = {}
# the wav is limited sample by sample, and a compressed copy can still jump over it between samples: this one looks four times as finely
SAFE = "aresample=192000,alimiter=limit=0.74:attack=2:release=60:level=false,aresample=48000"
font = lru_cache(None)(lambda size: ImageFont.truetype(FONT, size))


def plates():
    if "grain" not in STORE:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.random.default_rng(1)
        g = [gaussian_filter(r.standard_normal((H, W)).astype(np.float32), .8) for _ in range(5)]
        STORE["grain"] = [a / a.std() * .026 for a in g]
        d = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2
        a, b = np.maximum(np.abs(xx - W / 2) - (W / 2 - 104), 0), np.maximum(np.abs(yy - H / 2) - (H / 2 - 104), 0)
        STORE["vig"], STORE["gate"], STORE["xy"] = 1.06 - .52 * np.clip(d, 0, 1) ** 1.35, np.clip((78 - np.hypot(a, b)) / 5 + .5, 0, 1), (xx, yy)
    return STORE


def develop(c, f, irises=()):
    """Grain, scratches, a halo round the whites, a gate that does not sit quite still."""
    p, SS = plates(), c.SS
    c.s.flush()
    a = np.ndarray((H * SS, c.s.get_stride()), np.uint8, c.s.get_data())[:, 1:W * SS * 4:4]
    g = a.reshape(H, SS, W, SS).astype(np.float32).mean((1, 3)) / 255 if SS > 1 else a.astype(np.float32) / 255
    for s, x, y, size, v in c.words:
        f_ = font(size)
        w = int(f_.getlength(s)) + 40
        m = Image.new("L", (w, size * 2))
        ImageDraw.Draw(m).text((w / 2 + x % 1, size * 1.4 + y % 1), s, font=f_, fill=255, anchor="ms")
        X, Y = int(x) - w // 2, int(y) - int(size * 1.4)
        x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + w), min(H, Y + size * 2)
        if x1 > x0 and y1 > y0:
            q = np.asarray(m, np.float32)[y0 - Y:y1 - Y, x0 - X:x1 - X] / 255
            g[y0:y1, x0:x1] = g[y0:y1, x0:x1] * (1 - q) + v * q
    r = np.random.default_rng(1000 + f)
    xx, yy = p["xy"]
    for at, x, y, way in irises:
        d = .42
        k = (at - c.t) / d if way == "out" else (c.t - at) / d
        if 0 <= k < 1 and (way == "in" or c.t < at):
            R = 1350 * (k * k * (3 - 2 * k))
            g = g * np.clip((R - np.hypot(xx - x, yy - y)) / 3 + .5, 0, 1) + .03
    g = np.roll(g, (int(r.integers(-1, 2)), int(r.integers(-1, 2))), (0, 1))                                        # the film does not sit quite still
    small = np.clip(g[::4, ::4] - .72, 0, 1)
    halo = np.asarray(Image.fromarray(gaussian_filter(small, 3.5)).resize((W, H), Image.BILINEAR))
    g = gaussian_filter(g, .6) + .30 * halo
    g = (.055 + .90 * np.clip(g, 0, 1.03)) * (1 + .012 * r.normal())
    n = p["grain"][f % 5]
    g = g + (n[::-1] if f % 2 else n[:, ::-1])
    for k, x0 in enumerate((388, 731)):                              # scratches come and go
        if (f // 7 + 3 * k) % 5 < 3:
            x = int(x0 + 6 * sin(f * .21 + k) + r.integers(-1, 2))
            g[:, x:x + 2] += (.95 - g[:, x:x + 2]) * (.16 + .10 * r.random())
    for _ in range(int(r.integers(5, 16))):
        x, y, q = r.random() * W, r.random() * H, 1 + r.random() ** 3 * 4.5
        x0, y0 = max(0, int(x - 7)), max(0, int(y - 7))
        s = np.s_[y0:int(y + 8), x0:int(x + 8)]
        g[s] *= 1 - .7 * np.clip(q - np.hypot(xx[s] - x, yy[s] - y) + .5, 0, 1)
    g = np.clip(g * p["vig"], 0, 1) * p["gate"] + .03 * (1 - p["gate"])
    return (np.clip(g[..., None] * np.array([1.0, .975, .925], np.float32), 0, 1) * 255 + .5).astype(np.uint8)


# ---------- a film ----------
_now = None                                                          # the film the workers are drawing: set before they are forked, so nothing has to be sent


def _full(f):
    return _now.draw(f)


def _small(f):
    try:
        return Image.fromarray(_now.draw(f, 1)).resize(_now.small, Image.LANCZOS)
    except Exception as e:
        raise RuntimeError(f"frame {f}, {f / _now.fps:.2f} s: {type(e).__name__}: {e}") from e


def _home():
    """The folder of the film that is being made: the first caller that is not this package."""
    f = sys._getframe(1)
    while f and Path(f.f_code.co_filename).resolve().parent == Path(__file__).resolve().parent:
        f = f.f_back
    p = Path(f.f_code.co_filename) if f else Path("x")
    return p.resolve().parent if p.exists() else Path.cwd()


def workers():
    """Two cores stay free for the person."""
    return max(1, min(7, (os.cpu_count() or 2) - 2))


class Film:
    """shots is [(start in seconds, fn(c)), ...]; fn draws the frame at film time c.t. score() returns a Band. irises is [(time, x, y, "in" or "out"), ...].
    loop=True is for a film that goes round for ever: the last picture has to lead into the first, and the sound's tail is laid over its own start."""
    def __init__(self, name, length, shots, score=None, irises=(), out=None, fps=FPS, size=(W, H), loop=False):
        self.name, self.length, self.score, self.irises, self.fps, self.size, self.loop = name, length, score, list(irises), fps, tuple(size), loop
        self.small = (270, 480) if size[1] > size[0] else (480, round(480 * size[1] / size[0]))
        self.shots, self.store = sorted(shots, key=lambda s: s[0]), {}
        self.out = Path(out) if out else _home() / "out"
        self.frames = int(length * fps + 1e-6)

    def draw(self, f, ss=2):
        t = f / FPS + 1e-4
        c = Canvas(W, H, ss, self.store.setdefault(ss, {}))
        c.t = t
        [fn for a, fn in self.shots if t >= a - .001][-1](c)
        return develop(c, f, self.irises)

    def _pool(self, job, frames, chunk=6):
        global _now
        _now = self
        self.before()
        with get_context("fork").Pool(workers()) as pool:
            yield from pool.imap(job, frames, chunksize=chunk)

    def before(self):
        """Anything the workers should share."""

    def _path(self, name):
        self.out.mkdir(parents=True, exist_ok=True)
        return self.out / name

    def still(self, t, name=None):
        """One frame, full size."""
        p = self._path(name or f"still-{t:05.2f}.png")
        Image.fromarray(self.draw(int(round(t * self.fps)))).save(p)
        return p

    def sheet(self, a=0, b=None, step=1., name="sheet.png"):
        """Small frames from a to b on one picture, to judge the movement by."""
        fs = [int(round(x * self.fps)) for x in np.arange(a, min(b or self.length, (self.frames - 1) / self.fps + .001), step)]
        (sw, sh), n = self.small, min(12, len(fs))
        im = Image.new("RGB", (n * (sw + 6) + 6, -(-len(fs) // n) * (sh + 32) + 6), "#FBF3E4")
        d = ImageDraw.Draw(im)
        for i, (f, small) in enumerate(zip(fs, self._pool(_small, fs))):
            x, y = 6 + i % n * (sw + 6), 6 + i // n * (sh + 32)
            im.paste(small, (x, y)), d.text((x + 4, y + sh + 22), f"{f / self.fps:.2f}", font=font(26), fill="#B23A2E", anchor="ls")
        im.save(self._path(name))
        return self.out / name

    def close(self, spots, name="close.png"):
        """Hands and faces, large, side by side: spots is [(film time, x, y, width), ...], x and y the top left corner of a square."""
        ims = []
        for t, x, y, w in spots:
            im = Image.fromarray(self.draw(int(round(t * self.fps)))).crop((int(x), int(y), int(x + w), int(y + w))).resize((560, 560), Image.LANCZOS)
            ImageDraw.Draw(im).text((10, 548), f"{t:.2f}", font=font(34), fill="#B23A2E", stroke_width=4, stroke_fill="#FBF3E4", anchor="ls")
            ims.append(im)
        n = min(4, len(ims))
        out = Image.new("RGB", (n * 566 + 6, -(-len(ims) // n) * 566 + 6), "#FBF3E4")
        for i, im in enumerate(ims):
            out.paste(im, (6 + i % n * 566, 6 + i // n * 566))
        out.save(self._path(name))
        return self.out / name

    def board(self, pictures, name="storyboard.png", cols=5):
        """The storyboard: pictures is [(film time, "what happens"), ...]."""
        pw, ph, m, t = 324, round(324 * self.size[1] / self.size[0]), 18, 112
        fs, rows = [int(round(a * self.fps)) for a, _ in pictures], -(-len(pictures) // cols)
        im = Image.new("RGB", (cols * (pw + m) + m, rows * (ph + t) + m), "#FBF3E4")
        d = ImageDraw.Draw(im)
        for i, ((at, what), small) in enumerate(zip(pictures, self._pool(_small, fs, 1))):
            x, y = m + i % cols * (pw + m), m + i // cols * (ph + t)
            im.paste(small.resize((pw, ph), Image.LANCZOS), (x, y))
            d.text((x + 2, y + ph + 26), f"{i + 1}", font=font(28), fill="#2A2438", anchor="ls"), d.text((x + pw - 2, y + ph + 26), f"0:{int(at):02d}", font=font(28), fill="#B23A2E", anchor="rs")
            lines = [""]
            for w in what.split():
                if font(23).getlength(lines[-1] + w) > pw - 6:
                    lines.append("")
                lines[-1] += w + " "
            for k, l in enumerate(lines[:3]):
                d.text((x + 2, y + ph + 52 + 24 * k), l, font=font(23), fill="#2A2438", anchor="ls")
        im.save(self._path(name))
        return self.out / name

    def player(self, rate=6):
        """A page that plays small frames against the sound, to judge the timing before anything is rendered. Open it in a browser."""
        def packed(im):
            b = io.BytesIO()
            im.save(b, "JPEG", quality=72)
            return base64.b64encode(b.getvalue()).decode()
        pics = [packed(im) for im in self._pool(_small, range(0, self.frames, max(1, round(self.fps / rate))))]
        wav = self.sound()
        mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-b:a", "160k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
        p = self._path(f"{self.name}-timing.html")
        p.write_text(f"""<!DOCTYPE html><meta charset=utf-8><title>{self.name}: timing</title><style>body{{margin:0;height:100vh;display:grid;place-content:center;justify-items:center;gap:14px;background:#1b1917;color:#f1e9da;font:16px system-ui}}img{{height:calc(100vh - 130px);border-radius:10px}}audio{{width:min(420px,90vw)}}</style>
<img id=i alt="the film, in small frames"><audio id=a controls src="data:audio/mpeg;base64,{base64.b64encode(mp3).decode()}"></audio><div id=t>0.0 s</div>
<script>const F={pics};const show=()=>{{const t=a.currentTime;i.src="data:image/jpeg;base64,"+F[Math.min(F.length-1,Math.floor(t*{self.fps / max(1, round(self.fps / rate))}))];document.getElementById("t").textContent=t.toFixed(1)+" s";requestAnimationFrame(show)}};const a=document.getElementById("a"),i=document.getElementById("i");show()</script>""")
        return p

    def sound(self):
        from .sound import SR, Band
        p, n = self._path(f"{self.name}.wav"), int(self.frames / self.fps * SR)
        y = self.score()
        y = y.room(.12, .45) if isinstance(y, Band) else y
        if self.loop:
            y = y[:n] + np.pad(y[n:2 * n], ((0, max(0, 2 * n - len(y))), (0, 0)))[:n]
        self.finish_sound(y[:n], p)
        return p

    def finish_sound(self, y, path):
        from .sound import master
        master(y, self.length, path, self.loop)

    def seam(self):
        """How big the step from the last picture to the first is, against an ordinary step: about 1 is a clean loop."""
        g = [self.draw(f, 1).astype(np.float32).mean(2)[::4, ::4] for f in (self.frames - 3, self.frames - 2, self.frames - 1, 0, 1, 2)]
        d = [float(np.abs(a - b).mean()) for a, b in zip(g, g[1:])]
        return round(d[2] / max(.2, np.mean(d[:2] + d[3:])), 2)

    def render(self):
        """name.mp4, the master, and name-upload.mp4, a lighter copy to post."""
        wav = self.sound()
        enc = lambda crf, path, *more: ["-map", "0:v", "-map", "1:a", "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-crf", crf, *more, "-preset", "medium", "-af", SAFE, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(path)]
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.size[0]}x{self.size[1]}", "-framerate", str(self.fps), "-i", "-", "-i", str(wav),
                               *enc("19", self._path(f"{self.name}.mp4")), *enc("26", self._path(f"{self.name}-upload.mp4"), "-maxrate", "10M", "-bufsize", "20M")], stdin=subprocess.PIPE)
        for f, a in enumerate(self._pool(_full, range(self.frames))):
            ff.stdin.write(a.tobytes())
            if f % (10 * self.fps) == 0:
                print(f"{f / self.fps:.0f} of {self.length:.0f} s", flush=True)
        ff.stdin.close()
        if ff.wait():
            raise SystemExit("ffmpeg stopped; its message is above")
        return self.out / f"{self.name}-upload.mp4"

    def main(self):
        """film.py still 3.5 [7 ...] | sheet [from to step [name]] | close t,x,y,width [...] | player | sound | seam | render"""
        a = sys.argv[1:]
        if a[:1] == ["still"] and len(a) > 1:
            print(*[self.still(float(t)) for t in a[1:]], sep="\n")
        elif a[:1] == ["sheet"]:
            print(self.sheet(*[float(x) for x in a[1:4]], **({"name": a[4]} if len(a) > 4 else {})))
        elif a[:1] == ["close"] and len(a) > 1:
            print(self.close([tuple(float(v) for v in q.split(",")) for q in a[1:]]))
        elif a[:1] in (["player"], ["sound"], ["seam"], ["render"]):
            print(getattr(self, a[0])())
        else:
            raise SystemExit(self.main.__doc__)
