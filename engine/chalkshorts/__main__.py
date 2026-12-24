"""Every call a film can use, one line each: ./py -m chalkshorts"""
import inspect
from . import canvas, cast, draw, film, lettering, motion, photo, sound


def card():
    out = []
    for m in (motion, draw, lettering, cast, canvas, film, sound, photo):
        out.append(f"\n{m.__name__.split('.')[-1]}: {(m.__doc__ or '').split('. ')[0].split(chr(10))[0]}")
        for n, o in vars(m).items():
            if n.startswith(("_", "h_")) or getattr(o, "__module__", m.__name__ if n == "hz" else "") != m.__name__ or not callable(o):
                continue
            own = [(n, o)] if not inspect.isclass(o) else [(n, o)] + [(f"  .{k}", f) for k, f in vars(o).items() if inspect.isfunction(f) and not k.startswith("_")]
            for k, f in own:
                out.append(f"{k}{str(inspect.signature(f)).replace('(self, ', '(').replace('(self)', '()')}  {(f.__doc__ or '').strip().split(chr(10))[0]}".rstrip())
    return "\n".join(out).strip()


if __name__ == "__main__":
    print(card())
