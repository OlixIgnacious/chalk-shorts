"""Every example still draws what it drew when it was approved.

On the kind of machine and the library versions the reference was made with, frames must match to the last bit. Anywhere else a font or an edge may land
a hair differently, so small copies are compared instead."""
import json
import tempfile
from multiprocessing import get_context
from pathlib import Path
import numpy as np
import pytest
from common import ROOT, REF, film_of, fingerprint, levels, small, versions

NAMES = sorted(p.stem for p in REF.glob("*.json"))
FILM = None


def job(f):
    a = FILM.draw(f)
    return fingerprint(a), small(a)


@pytest.mark.parametrize("name", NAMES)
def test_frames(name):
    global FILM
    ref, FILM = json.loads((REF / f"{name}.json").read_text()), film_of(name)
    z = np.load(REF / f"{name}.npz")
    FILM.before()
    with get_context("fork").Pool(4) as pool:
        got = pool.map(job, [int(f) for f in ref["frames"]], chunksize=2)
    far = [f for f, (_, s), r in zip(ref["frames"], got, z["small"]) if np.abs(s.astype(int) - r).mean() > 1.5]
    assert not far, f"frames that look different: {far}"
    if versions() == ref["versions"]:
        off = [f for (f, h), (g, _) in zip(ref["frames"].items(), got) if g != h]
        assert not off, f"frames that are not identical: {off}"


@pytest.mark.parametrize("name", NAMES)
def test_sound(name):
    ref, film = json.loads((REF / f"{name}.json").read_text()), film_of(name)
    film.out = Path(tempfile.mkdtemp())
    path = film.sound()
    got, want = np.array(levels(path)), np.array(ref["levels"])
    assert got.shape == want.shape and np.abs(got - want).max() < 1.5
    if versions() == ref["versions"]:
        assert fingerprint(np.frombuffer(path.read_bytes(), np.uint8)) == ref["wav"]


def test_no_example_reaches_into_another():
    for d in (ROOT / "examples").iterdir():
        for p in d.glob("*.py"):
            assert "examples" not in p.read_text(), p


def test_the_loop_has_no_seam():
    film = film_of("the-whale")
    assert film.loop and .5 < film.seam() < 1.6
