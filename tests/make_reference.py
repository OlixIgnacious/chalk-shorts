"""Draws the reference frames again. Only for a change that is meant to look different: python tests/make_reference.py <example>"""
import json
import sys
import numpy as np
from common import REF, film_of, fingerprint, small, versions

name = sys.argv[1]
film = film_of(name)
old = json.loads((REF / f"{name}.json").read_text())
frames = [int(f) for f in old["frames"]]
draws = {f: film.draw(f) for f in frames}
old.update(versions=versions(), frames={str(f): fingerprint(a) for f, a in draws.items()})
(REF / f"{name}.json").write_text(json.dumps(old, indent=1) + "\n")
np.savez_compressed(REF / f"{name}.npz", frames=np.array(frames), small=np.array([small(a) for a in draws.values()]))
