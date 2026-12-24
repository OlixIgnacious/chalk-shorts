# A cartoon living in a photograph

Read `rubber-hose.md` first: the same cast, the same jokes and timing, in black and white ink on a colour photo. This is what is different. `examples/begin/` is a finished 12 s film, `examples/sukoon/` a 35 s one with five views: read the parts you need.

## A photo that works
One flat surface seen a little from above, one thing to hide behind or climb into, one or two small things to pick up, soft light. Better 3000 pixels wide or more. No people: ask for
another photo if somebody's face or body is in it. Screens, letters, addresses, name tags and brand marks get blurred, and tell the person which.

## The map: `scene.json`
Everything known about the photo goes here, in the photo's own pixels.
```json
{"photo": "photo.png", "outlines": {"mug": [[1225, 1010], [1260, 960]]}, "views": {"wide": [1108, 62, 1.115]}, "light": {"white": [1650, 1350, 40], "lean": [4, 4]}, "blur": [[2300, 80, 2500, 160, 14]]}
```
- `outlines`: 12 to 30 points round each thing. What the character stands behind, the opening it climbs into, the liquid, and whole things it picks up. A handle is its own outline.
- `views`: left, top, enlargement of a 1080 x 1920 frame. Two or three framings make a film; stay under 1.6 times unless the photo is very sharp.
- `light`: `white` is the middle and half width of something truly white in the photo, which sets the colour of the paint; `dim` (0 to 1) if it comes out grey; `lean` is which way the photo's own shadows go;
  `fall` (y, distance, amount) if the light fades towards us; `soft` (.55) higher if the photo is less sharp.
- `blur`: left, top, right, bottom, how much.

1. `./py -m chalkshorts.photo clean <their file> photo.png`. Work only from this copy; it has no place, date or phone in it.
2. `./py -m chalkshorts.photo grid photo.png grid.png`, and again with a box round each thing, to read positions from.
3. Write the outlines, then `snap scene.json <name> 20` for each. It pulls them on to the real edge.
4. `./py -m chalkshorts.photo check scene.json check.png` shows every outline enlarged and a mouse behind it. Look at it closely. The person sees this picture before anything is animated.

## Finding the story
List what is in the picture and what each thing could be for somebody twelve centimetres tall: a mug is a hot tub, a book is a stage, a keyboard is a piano that gives you away, a fridge is a cliff. Use what is written on
things. The best last line is something that was in the photo all along.

## The film
```python
from chalkshorts.photo import PhotoFilm, oval
def scene(s): ...
film = PhotoFilm("name", LENGTH, Path(__file__).with_name("scene.json"), [(0, "wide", scene)], score, bases={"wide": fill_the_mug})
```
A scene gets `s`, one frame, with `s.t` the film time. Draw back to front:
- `s.dark(points, amount, softness)` shade; `s.feet((x, y, half width), lift=0)` where shoes meet the table, always, and before the character.
- `s.toon(lambda c: toon(c, "mouse", x, y, .8), keep=s.behind("mug"))`. x, y is the feet. `keep` is what shows: `s.behind(...)`, `s.mask("opening")`, `s.above(x, y, half width)` for standing in a liquid, or several multiplied.
  A hand that comes over an edge is a second `s.toon` without `keep`: draw the character with `armless=True`, then `c.hose` and `c.mitt`.
- `s.stamp("biscuit", x, y, rot, sx, sy)` a real thing, picked up and put anywhere. In a base, `s.heal("biscuit", dx, dy)` covers the place it left with the photo from (dx, dy) further on.
- `s.ripple(x, y, rx, ry, amount, s.mask("coffee"))`, `s.steam(x, y, amount)`, `s.glow(x, y, r, colour, amount)`, `s.dust(x, y, at)`, `s.say("PLOP!", x, y, h, w, rot, at, until)`, `s.camera(zoom, x, y)`.
- `bases` change a view's photograph once, before anything moves: a drink poured in, a blurred background, something healed away.

## What gives it away
- No shadow, or one that leans the other way from the photo's. A foot that is not on the surface. The same size at the back of the table as at the front.
- An edge that shows through. Look at every place where ink passes behind something, enlarged.
- Whites that are whiter, or greyer, than the white things in the photo.
- The joke would work anywhere. It has to need this photo.
