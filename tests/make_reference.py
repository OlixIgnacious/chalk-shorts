"""Draws an example's reference frames and sound: python tests/make_reference.py <example>. Again only for a change that is meant to look or sound different."""
import json
import sys
import tempfile
from pathlib import Path
import numpy as np
from common import REF, film_of, fingerprint, levels, small, versions

name = sys.argv[1]
film = film_of(name)
p = REF / f"{name}.json"
old = json.loads(p.read_text()) if p.exists() else {}
frames = [int(f) for f in old.get("frames", np.linspace(3, film.frames - 4, 16).astype(int))]
film.before()
film.out = Path(tempfile.mkdtemp())
draws = {f: film.draw(f) for f in frames}
wav = film.sound()
old.update(versions=versions(), wav=fingerprint(np.frombuffer(wav.read_bytes(), np.uint8)), levels=levels(wav), frames={str(f): fingerprint(a) for f, a in draws.items()})
(REF / f"{name}.json").write_text(json.dumps(old, indent=1) + "\n")
np.savez_compressed(REF / f"{name}.npz", frames=np.array(frames), small=np.array([small(a) for a in draws.values()]))
