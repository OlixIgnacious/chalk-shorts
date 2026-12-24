# Drawing matchbox labels

Read the parts of `rubber-hose.md` on what makes these funny, on sound and on checking first. This look is an old Indian matchbox label: three inks and black on cheap card, dots for the half tones, plates printed a little
out of line, Hindi lettering, and boxes standing on a painted shelf under a warm bulb. `examples/the-matchbox-tiger/` is a finished 33 s film: `shelf.py` has every shot as one still, `film.py` moves them.

It suits stories that climb from picture to picture: somebody leaves their own label, goes through the others, and changes them. The jokes the look gives you: the black outline moves first and the colours arrive late;
ink runs when it gets wet; an empty label keeps the hole; another label moves in; paper tastes of paper. Shops, festivals, trains, sweets, monsoon and brass bands all fit.

## A label
```python
from chalkshorts.litho import *
from chalkshorts.litho_cast import *
L = Label(1.5)
border(L, RE, YE, "बाघ छाप", YE, RE, YE), rays(L, 350, 520, WH, YE)
with L.at(318, 836, 0, 1.08): sit(L, look=(1, 0), mouth="lick")
picture = print_(L, INKS, seed=1)
```
- A label is 700 x 1000 in its own units. A colour is `(yellow, red, blue)`, 0 to 1, or `"K"` for solid black: `WH` card, `YE`, `RE`, `BL`, `GR`, `OR` orange, `PK` pink. Print the same drawing with other `inks` and it is another label.
- `L.shape(points, colour, outline, inside=fn)`, `L.line(points, width or [widths], colour)`, `L.band`, `L.rect`, `L.flat`, `L.word(text, x, y, size, colour, font="hindi" or "slab", edge=5)`, `with L.at(x, y, turn, size, sx):`. Three or four flat colours, fat outlines, no shading.
- The tiger: `sit`, `leap`, `pose(L, arms, legs, ...)`, `head`, `limb`, `paw`, `tail`; `hand` and `arm` for holding, with the far arm drawn before the thing and the near one after it. Others: `elephant`, `engine`, `fish`, `mango`, and whole labels `bagh`, `hathi`, `rail`, `chand`,
  `machhli`, `aam`. `bagh(L, gone=True)` leaves the hole. `loose(L, draw, yel, red, run, ink)` gives the plates of a figure whose colours have come away: pass it as `print_(L, amounts=...)`.
- Invent every name and picture. Never a real brand's label. Check Hindi spelling twice, and give the meaning to the person.

## The shelf
`S = Scene(wall())`, `plank(S, y, seed)`, `box(S, picture, x, y, width, turn)` (x left, y the foot), `match_(S, x, y, turn, length)`, then `light(S.im, x, y)` and `bulb(im, x, y)`. Paint what stands still once (`functools.lru_cache`), and draw only the boxes that move.

## The film
`film = PrintFilm("name", LENGTH, [(0, one), (2.5, two)], score, push=[(0, 1, 1.05)], kick=[(7.25, 9)])`. A shot is `fn(t)` and returns the lit picture; `push` leans in, `kick` shakes on a hit. Twelve pictures a second; a leap is 5 to 8 of them.
For the band, `fresh()` first in `score()`, then `harm`, `bend`, `tanpura`, `santoor`, `na`, `ge`, `te`, `dhol`, `manjira`, `tin`, `whistle`, `chuff`, `slap`, `water`, `crackle`, `muffle`, `rise`.
