# Drawing in cut paper

Read the parts of `rubber-hose.md` on what makes these funny, on sound and on checking first; they hold here. This is a different way to make the pictures: colour, eight pictures a second, every shape a sheet
of paper with grain, a torn white rim and a real shadow on what lies under it. Characters are cut once, whole, and then only moved: they slide, tilt, hop, squash and swap faces, like a toy theatre. A limb that has to
bend is its own sheet. `examples/the-snore/` is a 70 s comedy with a cast of eight, `examples/the-whale/` a 9.6 s loop.

It suits night, weather, seasons, houses cut open, big things rising behind small ones, bedtime and warmth. For fast physical gags with bending arms, rubber hose is better.

## Cutting
```python
from chalkshorts.paper import *
from chalkshorts.paper_cast import *
CUT = dict(night=lambda: full(1300, 2300, "#16224A", "#1E2D5C", 172, ("#4A4A7C", 700, 1500)), bear=lambda: bear("shut", False), lamp=lamp)
```
- Every piece is a function without arguments that returns a sprite, named in `CUT`. They are kept on disk, and only what you change is cut again.
- `Cut(w, h)` glues a thing together: `.add(points, colour, second colour, rim=2, tear=.9, sh=(4, 5, .35))`, `.line(points, width, colour)`, `.eyes([(x, y), (x, y)], r, mode)`, `.glue(sprite, dx, dy, scale)`, `.done()`. Points come from `smooth([...])`,
  `circle(x, y, r, ry)`, `box(x, y, w, h)`, `strip(line, width)`. Give two close colours: the paper is painted, not printed. Leave 20 pixels of air round everything.
- `sheet(size, points, c1, c2, seed, tear, rim, fade=(colour, y0, y1))` one piece, `over(under, on top, shadow)`, `stamp(size, [polygons], c1, c2, seed)` many small ones, `pil()` to finish by hand.
- The cast: `mouse`, `hedgehog`, `hare`, `bear`, `fox`, `whale`, `snail`, `hanger` (Mouse holding something) with mode open / shut / wow / strain, `mina` and `grandma` (people). `CAST["bear"]` gives (function, feet, height, usual size).
  Scenery: `full`, `drape`, `swell`, `star`, `crescent`, `land`, `grass`, `pine`, `flake`, `cloud`, `wave_row`, `curl`, `drop`, `boat_back`, `boat_front`, `bird`, `pot`.
- `letters(text, FONT, size, colour, rim, rim colour, seed)` is for one-off words. The film's own lines go in `words`.

## Laying it out
```python
def tree(p):
    p.look(1.1, 540, 540, 1500, 1500)
    p.bg("night", 540, 960, shadow=None)
    p.put("bear-shut", 540, 1500, (290, 540), scale=.8, rot=2 * p.s(.3))
film = PaperFilm("name", LENGTH, [(0, tree), (30, next_door)], CUT, score, words=[("Bear went to sleep.", .5, 4.2, 540, 330, 124, CREAM, 10, "#22305E")])
```
- Back to front. `p.sec` is film time. `p.put(name, x, y, anchor)`: the anchor is the point on the sheet that lands on (x, y); for a character, the feet. `scale`, `rot`, `sx` (-1 turns round, below 1 squashes), `tint=(colour, amount)` for dusk, `op`, `blur`.
- Shadow says how high a sheet lies: `(offset, blur, strength)`, about (6, 8, .35) for something flat on the wall and (18, 24, .4) for something close to us. The sky has none.
- `p.s(k, phase)` sways k times a bar, `p.j(a)` is a hand's tremble. `ss(a, b, t)` goes softly from 0 to 1, `back(a, b, t)` overshoots. Something put down starts moving one picture before its sound.
- Faces change by swapping the sheet: cut `bear-open`, `bear-shut`, `bear-wow`. A blink is one or two pictures of `shut` every few seconds.
- `words`: one short line at a time, deadpan, at x 540 and y 330 to 480, 110 to 130 high, gone before the next. The narrator never explains the joke.

## A loop
`PaperFilm(..., loop=True)`, 8 to 10 seconds, a whole number of bars. Every sway takes a whole number of turns in the loop (`math.sin(TAU * k * sec / LENGTH)`, k whole). Whatever comes up goes down again before the end. Make `score()` twice as long
as the loop and let the last notes ring: the tail is laid over the start. `./py film.py seam` compares the step from the last picture to the first with an ordinary one; about 1 is clean, over 1.6 shows. `loop=True` works in every look.

## Before you call it done
Look at arms and hands enlarged: a sleeve joins the body, a hand is a mitten with a thumb, an arm does not curl like a tube. Dark ink needs a paler sheet behind it. Check that words do not lie over a face, and that small friends in front are not lost
against a sheet of the same colour.
