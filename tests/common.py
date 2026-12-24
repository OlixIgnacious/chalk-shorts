import hashlib
import importlib.util
import platform
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "tests/reference"
sys.path.insert(0, str(ROOT / "engine"))

fingerprint = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
small = lambda a: a.reshape(a.shape[0] // 10, 10, a.shape[1] // 10, 10, 3).mean((1, 3)).round().astype(np.uint8)


def versions():
    import cairo
    import PIL
    import scipy
    ff = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split()[2]
    return dict(numpy=np.__version__, scipy=scipy.__version__, pillow=PIL.__version__, cairo=cairo.cairo_version_string(), ffmpeg=ff, machine=f"{platform.system()} {platform.machine()}")


def levels(wav):
    """How loud every quarter of a second is, in decibels: the shape of a soundtrack, the same on any computer."""
    with wave.open(str(wav)) as w:
        y, n = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1) / 32768, w.getframerate() // 4
    y = y[: len(y) // n * n].reshape(-1, n)
    return [round(float(v), 1) for v in 20 * np.log10(np.sqrt((y ** 2).mean(1)) + 1e-3)]


def film_of(name):
    """An example's Film, with its own folder first on the path."""
    d = ROOT / "examples" / name
    for m in ("film", "sets", "score"):
        sys.modules.pop(m, None)
    sys.path.insert(0, str(d))
    try:
        spec = importlib.util.spec_from_file_location("film", d / "film.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
    finally:
        sys.path.remove(str(d))
    return m.film
