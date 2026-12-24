import hashlib
import importlib.util
import sys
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
    return dict(numpy=np.__version__, scipy=scipy.__version__, pillow=PIL.__version__, cairo=cairo.cairo_version_string())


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
