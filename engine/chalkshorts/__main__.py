"""Every call a film can use, one line each: ./py -m chalkshorts [hose | photo | paper | matchbox]"""
import importlib
import inspect
import sys

LOOKS = dict(hose=("motion", "draw", "lettering", "cast", "canvas", "film", "sound"), photo=("photo", "motion", "lettering", "cast", "canvas", "film", "sound"),
             paper=("paper", "paper_cast", "shapes", "film", "sound"), matchbox=("litho", "litho_cast", "film", "sound"))


def card(look="hose"):
    out = []
    for name in LOOKS[look]:
        m = importlib.import_module(f".{name}", __package__)
        out.append(f"\n{name}: {(m.__doc__ or '').split('. ')[0].split(chr(10))[0]}")
        for n, o in vars(m).items():
            o = inspect.unwrap(o) if callable(o) else o
            if n.startswith(("_", "h_")) or getattr(o, "__module__", m.__name__ if n == "hz" else "") != m.__name__ or not callable(o):
                continue
            own = [(n, o)] if not inspect.isclass(o) else [(n, o)] + [(f"  .{k}", f) for k, f in vars(o).items() if inspect.isfunction(f) and not k.startswith("_")]
            for k, f in own:
                out.append(f"{k}{str(inspect.signature(f)).replace('(self, ', '(').replace('(self)', '()')}  {(f.__doc__ or '').strip().split(chr(10))[0]}".rstrip())
    return "\n".join(out).strip()


if __name__ == "__main__":
    look = (sys.argv[1:] or ["hose"])[0]
    if look not in LOOKS:
        raise SystemExit(__doc__)
    print(card(look))
