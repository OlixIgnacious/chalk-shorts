# A new character

The cast is free to use, but a channel is remembered by its own face. Offer one: ask what the person's channel is about, and what they are like when things go wrong. That is the character.

Decide four things before drawing, and write them in `notes.md`: a silhouette nobody else in the film has, one thing they always wear or carry, what they want in every story, and how they fail. Then make a sheet, `out/cast.png`: standing,
from the back or side if it will be seen, five faces (pleased, flat, worried, delighted, squeezed shut), both hands holding something, and next to two of the cast for size. Show it, and **wait for a yes** before any story uses it.

- **Rubber hose.** A body is one entry in `WHO`: `WHO["cat"] = dict(WHO["fox"], g=.3, belly=.9, w=80, h=head_cat)`, with `g` the grey, `w` the half width, `top` and `bot` of the body, `head` where the head sits, `limb` its thickness, `near` and `far` the shoulders,
  `hip`, `mitt` and `shoe` sizes. `h` draws the head about its own middle, looking right: `def head_cat(c, eye, mouth, look): c.lid = .3; c.blob([...], .3); c.eyes([(-12, -20), (46, -26)], 22, 34, eye, look); c.mouth(60, 60, 60, mouth)`. Set `c.lid` to the head's grey
  first, or half shut eyes come out wrong, and `c.skin` to the muzzle's if it is not pale. After that `toon(c, "cat", ...)` takes every pose, `gape` included.
- **Paper.** A function that glues a `Cut` and takes `mode` (open, shut, wow), facing us. Note where the feet are and use that as the anchor.
- **Matchbox.** A function that draws on a `Label` with its feet at the origin.

Put it in the film's `sets.py`, and keep a copy in the person's project as `characters/<name>.py` with its sheet, so that the next film can use it. A character from somebody else's cartoon, game or book is not possible; an original with the same temper is.
