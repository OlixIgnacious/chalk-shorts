# chalk-shorts

Make funny, hand-made animated Shorts by talking to Claude. You bring an idea, or a clip you like; Claude writes the joke, draws the pictures, writes the music and animates it. Everything is
drawn in code, so any pose, colour or beat can be changed, and there is no image generator and nothing to pay per picture.

![Four pictures from Five More Minutes: a band plays at a sleeping bear, a whale lands on the bed, the bear wakes for biscuits, everybody gallops to work](assets/five-more-minutes.jpg)

*From "Five More Minutes", 36 seconds, the first film made with this plugin.*

## Install
In [Claude Code](https://code.claude.com):
```
/plugin marketplace add OlixIgnacious/chalk-shorts
/plugin install chalk-shorts@chalk-shorts
```
Then, once, `/chalk-shorts:setup`, and after that:
```
/chalk-shorts:make a bear who cannot get up on Mondays
```

**Status: early.** One look is ready, 1930s rubber hose. A cartoon living in your own photo, cut paper and matchbox print are next.

## What happens
1. **Reference.** If you share a clip, Claude tells you what it saw, what it would take from it and what it could not see or hear. A file or a screen recording works best.
2. **Pitch.** Three ideas, 30 to 38 seconds each. You pick.
3. **Stills**, then a **storyboard**. You say yes or change things.
4. **Music and timing.** A small page plays the pictures against the sound.
5. **Render**, only after you say yes: a master, and a lighter copy to post.

## What you need
- [Claude Code](https://code.claude.com) on macOS or Linux, on a plan that includes **Opus 5.6 or newer**. The drawing is always done by Opus, whatever your session uses.
- Python 3.11 or newer, Cairo and ffmpeg. `/chalk-shorts:setup` checks, and shows the command for anything missing.
- Some patience and some of your Claude allowance. The film above took about half an hour of drawing, not counting the person's own decisions, and would have cost about $9 at API prices.
  A smaller plan may reach its limit part way; the film folder keeps everything, so you can carry on later.

Claude cannot hear. It measures the sound and times it to the picture, but you are the one who listens.

## chalk or chalk-shorts?
[chalk](https://github.com/OlixIgnacious/chalk) turns a checked source into narrated lessons and videos, and its `/chalk-short` makes a fact-checked Short. chalk-shorts makes cartoons. They
do not need each other.

## Licence
Code: Apache 2.0. Characters: CC BY 4.0. See [CREDITS.md](CREDITS.md).

## Working on it
`python -m pytest tests` with `engine/requirements.txt` and pytest installed. The examples must keep drawing exactly what they drew when they were approved.
