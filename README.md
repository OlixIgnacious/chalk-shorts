# chalk-shorts

Make funny, hand-made animated Shorts by talking to Claude. You bring an idea, or a clip you like; Claude writes the joke, draws the pictures, writes the music and animates it. Everything is
drawn in code, so any pose, colour or beat can be changed, and there is no image generator and nothing to pay per picture.

**Status: early.** One look is ready, 1930s rubber hose. Cut paper, matchbox print and a cartoon living in your own photo are next. Not published yet.

```
/chalk-shorts:make a bear who cannot get up on Mondays
```

## What happens
1. **Reference.** If you share a clip, Claude tells you what it saw, what it would take from it and what it could not see or hear. A file or a screen recording works best.
2. **Pitch.** Three ideas, 30 to 38 seconds each. You pick.
3. **Stills**, then a **storyboard**. You say yes or change things.
4. **Music and timing.** A small page plays the pictures against the sound.
5. **Render**, only after you say yes: a master, and a lighter copy to post.

## What you need
- [Claude Code](https://code.claude.com) on macOS or Linux, on a plan that includes **Opus 5.6 or newer**. The drawing is always done by Opus, whatever your session uses.
- Python 3.11 or newer, Cairo and ffmpeg. `/chalk-shorts:setup` checks, and shows the command for anything missing.

## chalk or chalk-shorts?
[chalk](https://github.com/OlixIgnacious/chalk) turns a checked source into narrated lessons and videos, and its `/chalk-short` makes a fact-checked Short. chalk-shorts makes cartoons. They
do not need each other.

## Licence
Code: Apache 2.0. Characters: CC BY 4.0. See [CREDITS.md](CREDITS.md).

## Working on it
`python -m pytest tests` with `engine/requirements.txt` and pytest installed. The examples must keep drawing exactly what they drew when they were approved.
