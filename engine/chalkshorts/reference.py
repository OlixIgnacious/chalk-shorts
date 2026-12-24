"""What a reference video is made of, measured from the file itself.

  python -m chalkshorts.reference clip.mp4 [out folder]

Writes sheet.png (a picture from every shot and through the longest), motion.png (every frame of the busiest second) and reference.json: length, shape,
shots, drawings a second, colours, loudness and where the sounds hit. It never downloads anything: the person gives the file.
"""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .canvas import FONT

SR = 22050


def probe(path):
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate:stream_side_data=rotation:format=duration", "-of", "json", str(path)], capture_output=True, check=True, text=True).stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a, b = v["avg_frame_rate"].split("/")
    w, h = v["width"], v["height"]
    if any(abs(int(x.get("rotation", 0))) % 180 == 90 for x in v.get("side_data_list", [])):
        w, h = h, w
    return dict(seconds=round(float(d["format"]["duration"]), 2), width=w, height=h, fps=float(a) / float(b), sound=any(s["codec_type"] == "audio" for s in d["streams"]))


def frames(path, w, h, limit=180):
    """Every frame, small, as the video plays them; at most limit seconds."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(limit), "-i", str(path), "-vf", f"scale={w}:{h}", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def cuts(f, fps):
    """A cut is a frame far from the one before it and unlike the change going on around it. A fast move or a flash can fool it: look at the sheet."""
    g = f.astype(np.float32).mean(3)
    d = np.abs(np.diff(g, axis=0)).mean((1, 2))
    at, n = [0], max(3, int(fps * .4))
    for i in range(len(d)):
        near = np.r_[d[max(0, i - n):i], d[i + 1:i + 1 + n]]
        if d[i] > 14 and d[i] > 3.2 * (np.median(near[near > .3]) if (near > .3).any() else 1.) and i + 1 - at[-1] > fps * .2:
            at.append(i + 1)
    return at, d


def drawings(d, fps):
    """How many different pictures a second: a film drawn on twos repeats every picture."""
    if len(d) < 4 or d.max() < .3:
        return 0.
    moving = d > max(.12, .12 * np.percentile(d, 75))
    run = np.convolve(moving, np.ones(int(fps)), "valid") if len(d) > fps else np.array([moving.sum() * fps / len(d)])
    return float(np.percentile(run, 75))


def colours(f, n=6):
    im = Image.fromarray(f[:: max(1, len(f) // 40)].reshape(-1, f.shape[2], 3)).quantize(24, kmeans=2)
    p, total = np.array(im.getpalette()[:72]).reshape(-1, 3), im.width * im.height
    out = []
    for k, i in sorted(im.getcolors(), reverse=True):
        if i < len(p) and all(np.abs(p[i].astype(int) - np.array(q)).sum() > 60 for q, _ in out):
            out.append((p[i].tolist(), k / total))
    return [dict(hex="#%02X%02X%02X" % tuple(c), share=round(s, 2)) for c, s in out[:n]]


def sound(path, limit=180):
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-t", str(limit), "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    hop, win = 256, np.hanning(1024)
    if len(y) < 4096:
        return dict(hits=[])
    spec = np.array([np.log1p(60 * np.abs(np.fft.rfft(y[i:i + 1024] * win))) for i in range(0, len(y) - 1024, hop)])
    flux = np.maximum(0, np.diff(spec, axis=0)).mean(1)
    k = int(.12 * SR / hop)
    peak = [i for i in range(k, len(flux) - k) if flux[i] == flux[i - k:i + k + 1].max() and flux[i] > 1.6 * np.median(flux[max(0, i - 6 * k):i + 6 * k]) + .02]
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = [l.split()[1] for l in err.splitlines() if l.strip().startswith("I:")]
    return dict(lufs=float(lufs[-1]) if lufs else None, hits=[round((i + 1) * hop / SR + 512 / SR, 2) for i in peak])


def sheet(f, times, path, wide=10):
    h, w = f.shape[1:3]
    n = min(wide, len(times))
    im = Image.new("RGB", (n * (w + 6) + 6, -(-len(times) // n) * (h + 30) + 6), "#FBF3E4")
    d, font = ImageDraw.Draw(im), ImageFont.truetype(FONT, 22)
    for i, (k, label) in enumerate(times):
        x, y = 6 + i % n * (w + 6), 6 + i // n * (h + 30)
        im.paste(Image.fromarray(f[k]), (x, y)), d.text((x + 2, y + h + 21), label, font=font, fill="#B23A2E", anchor="ls")
    im.save(path)


def read(path, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    p = probe(path)
    k = 270 / max(p["width"], p["height"])
    f = frames(path, max(2, round(p["width"] * k)), max(2, round(p["height"] * k)))
    fps = len(f) / min(p["seconds"], 180) if p["seconds"] else p["fps"]
    at, d = cuts(f, fps)
    ends = at[1:] + [len(f)]
    still = np.ones(len(d), bool)
    still[[a - 1 for a in at[1:]]] = False
    r = dict(p, fps=round(fps, 2), shape="vertical" if p["height"] > p["width"] else "square" if p["height"] == p["width"] else "wide", shots=[dict(at=round(a / fps, 2), seconds=round((b - a) / fps, 2)) for a, b in zip(at, ends)],
             drawings_a_second=round(drawings(d[still], fps), 1), colours=colours(f), loop_gap=round(float(np.abs(f[-1].astype(int) - f[0]).mean()), 1))
    if p["sound"]:
        r["audio"] = sound(path)
        hits = np.array(r["audio"]["hits"])
        r["cuts_on_a_sound"] = f"{sum(bool(len(hits)) and np.abs(hits - a / fps).min() < .1 for a in at[1:])} of {len(at) - 1}"
    picks = []
    for a, b in zip(at, ends):
        n = max(1, min(8, round((b - a) / fps / 1.2)))
        picks += [(int(a + (b - a) * (i + .5) / n), f"{(a + (b - a) * (i + .5) / n) / fps:.1f}") for i in range(n)]
    sheet(f, picks[:: max(1, -(-len(picks) // 60))], out / "sheet.png")
    s = int(np.argmax(np.convolve(np.where(still, d, 0), np.ones(int(fps)), "valid"))) if len(d) > fps else 0
    sheet(f, [(i, f"{i / fps:.2f}") for i in range(s, min(len(f), s + int(fps)))], out / "motion.png")
    (out / "reference.json").write_text(json.dumps(r, indent=1) + "\n")
    return r


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    print(json.dumps(read(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "reference"), indent=1))
