# Drawing a rubber-hose Short

1080x1920, twelve drawings a second, black and white like a 1930s cartoon. Run Python with the film folder's own `./py`.
A film is `film.py`, with `score.py` (the tune and `CUE`, every time in the film) and, if it helps, `sets.py`. `from chalkshorts import *` brings the calls below;
the score uses `from chalkshorts.sound import *`. `./py -m chalkshorts` lists every call with its arguments; you should not need the source. In `examples/say-cheese/`, `film.py` shows how things move.

## What makes these funny
- One small want and one thing in the way. Somebody watching with the sound off gets it in the first second.
- It gets worse three times, each time differently; the last beat turns it round. No explaining, few or no words.
- Before anything happens, a small move the other way (anticipation). When it has happened, hold still long enough to read the face.
- Faces do the work: the looks go to the thing first, then the head, then the body. Someone deadpan next to someone panicking.
- Every action lands on a sound, and the music stops when something goes wrong. Put all times in one `CUE` dict that both score and pictures use.

## Drawing
`c` is the canvas; greys run 0 black to 1 white; y goes down; lines have an ink outline.
`c.blob(pts, grey, lw)` smooth closed shape · `c.shape(pts, grey, lw)` with corners · `c.oval(x, y, rx, ry, grey, lw, rot)` · `c.line(pts, width, grey, bend)`
`c.swell(pts, width)` brush line · `c.hose(a, b, bend, width, grey)` limb · `with c.at(x, y, scale, rot, flip, sx, sy):` · `c.text(s, x, y, size, grey)` · `c.sweat(x, y, k, angle)`
`wash(c, top, bottom)` background, `glow`, `stars`, `moon`, `shade(c, x, y, w)` ground shadow (draw it before the character), `lines(c, x, y, r0, r1)` impact,
`bg(c, "name", fn)` paints a set once, `camera(c, zoom, x, y)`, `shake(c, amount)`, `word(c, "BONK!", x, y, height, width, rot, at, seed, until)` big lettering that pops in.
`brush(c, "MONDAY", x, y, height, width, grey, rot, bounce, seed)` draws capitals, digits and ! ? . , ' - only. A line of it is about .95 x height per letter: keep it under 900 wide.
`sign(c, "BISCUITS", x, y, height, width, grey, rot, fit)` the same letters in plain strokes, for labels and boards.

## The cast
`toon(c, who, x, y, s, flip, rot, eye, mouth, look, near, far, feet, head, prop, behind, sx, sy, dy)`; who is bear, fox, hare, mouse, hog, sleeper (the bear, pale, for pyjamas: `prop=lambda d: pyjamas(d)`, nightcap and all). `whale(c, x, y, s, ...)`, `snail(c, x, y, s, ...)`.
- x, y is the feet on the ground, facing right; `flip=True` faces left. Heights at s=1: bear 520, hare 600 with ears, fox 420, mouse 380, hog 270, whale 510.
- `near`, `far` are the hands: `(x, y, bend, kind, angle)` in the character's own units, y up is negative, kind grip / open / point. Shoulders are at about 4/5 of body height. Keep a hand within reach (bear 260, others 200) or the arm turns to string.
- eye: pie, wide, flat (unimpressed), shut (happy), squeeze, faint, sleep, peek. mouth: smile, open, o, flat, worry, frown, teeth, gape. `look=(dx, dy)` within about .42, or `look(x, y, target_x, target_y, flip)`.
- `feet=((x, y, tilt), (x, y, tilt))`, `head=(dx, dy, rot)`; `sx`, `sy` squash and stretch: keep their product near 1.
- `prop=fn(c)` is drawn in the character's units between body and near hand, so it can be held; `behind=fn(c)` goes behind the body.
- `mouth="gape"` drops the whole jaw; `jaw` (0 to 1) says how far, so it can open and shut over a few drawings. To eat something, `bite=fn(c)` draws it going in, from
  the middle of the mouth and tilted with the head; it goes behind the lower lip by itself. Bring it from in front, down to y about 60, then shut the mouth and gulp.
  Never paint a mouth over a face: if a face cannot do something, choose another pose.
- Instruments go in `prop` or `behind`: `bass`, `fiddle`, `cymbal`, `cymbals`, `triangle`; `whale(tuba=True)`.
- Holding: a grip hand closes round the side, handle or rim of a thing, or an arm hugs it to the body. An open hand under or beside a thing does not read as holding. Every glove that shows needs an arm that shows.
- If `near` holds something, the thing goes in `prop`, at the same place as the hand. Fox's scarf and Hare's bow tie sit just under the chin and hide part of a gape.

## Movement
`u(t, a, d)` 0 to 1 from time a over d seconds · `ease` the same, softly · `pop(t, a)` in with an overshoot · `ring(t, a)` a knock dying away · `arc(t, a, d)` up and back
`mix(a, b, q)` between two numbers or places · `keys(t, (time, value), ...)` eased through several.
A picture depends on `c.t` alone. A move takes 2 to 5 drawings (.15 to .4 s); holds are .4 to 1 s; no important pose is shorter than .3 s. `c.pulse, c.metre, c.groove` make everyone bob on the beat.

## Sound
`b = Band(seconds)`; `b.add(sound, at, volume, pan)`; `score()` returns `b`. Notes are MIDI numbers.
Players: marimba, pluck, glock (note), fiddle, tuba (note, seconds), tick, bell, plink. Effects: thud, boing, slide(from, to, seconds), cymbal, noise(seconds, low, high), glug, hic, splat, hinge, snore_in, snore_out,
crowd(seconds), voice(((0, hz), (1, hz)), ((0, "a"), (1, "o")), seconds). `secs(d)` is a time axis for shaping one by hand.
Typical volumes: marimba .26, pluck .3, fiddle .09, tuba .13, thud .5, slide .1. Write your own tune, or arrange one published before 1900; never use a recording.

## Making it
```python
film = Film("name", LENGTH, [(0, scene_one), (2.5, scene_two)], score)
if __name__ == "__main__":
    film.main()
```
`./py film.py still 3.5 12` pictures · `./py film.py sheet 2 4 .0834` every drawing from 2 to 4 s · `./py film.py close 3.5,400,900,300` hands and faces enlarged (time, then left, top and width in the finished frame) · `./py film.py player` small frames against the sound, to open in a browser · `./py film.py render` the video.
`film.board([(0, "Monday, 6:00."), (2.5, "The clock rings.")])` the storyboard. Everything lands in `out/`.

## Before you call it done
Look at every still full size, then crop to hands, feet and faces and look again. Hands need a clear hold on what they hold; arms join at the shoulder; nothing floats; feet have a shadow; no limb crosses a face; words, and the face that carries the
last joke, are inside x 65-1015, y 270-1250: lower down, the app's own caption lies over them. A thing that is swung stays inside the frame. For movement, make a sheet of every drawing round each action. Fix what looks wrong and look again.
Go through every drawing where something touches a face or changes hands: that is where pictures break, and a sheet at one frame a second will not show it.
