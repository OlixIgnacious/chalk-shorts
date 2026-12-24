# chalk-shorts

Make funny, hand-made animated Shorts by talking to Claude. You bring an idea, or a clip you like; Claude writes the joke, draws the pictures, writes the music and animates it. Everything is
drawn in code, so any pose, colour or beat can be changed, and there is no image generator and nothing to pay per picture.

![The four looks: rubber hose, a cartoon in a photograph, cut paper, matchbox print](assets/looks.jpg)

**Four looks:** 1930s rubber hose, a cartoon living in your own photo, cut paper, and Indian matchbox print. More in the [gallery](GALLERY.md).

## Install
In [Claude Code](https://code.claude.com):
```
/plugin marketplace add OlixIgnacious/chalk-shorts
/plugin install chalk-shorts@chalk-shorts
```
Then, once, `/chalk-shorts:setup`, and after that:
```
/chalk-shorts:make a bear who cannot get up on Mondays
/chalk-shorts:photo my-desk.jpg
```
You can also just ask: "make me a paper loop of a whale at night", "design me a cartoon character for my channel", "something like this clip".

## What happens
1. **Reference, look, character.** If you share a clip, Claude tells you what it saw, what it would take from it and what it could not see or hear. A file or a screen recording works best.
2. **Pitch.** Three ideas, 30 to 38 seconds each. You pick.
3. **Stills**, then a **storyboard**. You say yes or change things.
4. **Music and timing.** A small page plays the pictures against the sound.
5. **Render**, only after you say yes: a master, and a lighter copy to post.

## What you need
- [Claude Code](https://code.claude.com) on macOS or Linux, on a plan that includes **Opus 5.6 or newer**. The drawing is always done by Opus, whatever your session uses.
- Python 3.11 or newer, Cairo and ffmpeg. `/chalk-shorts:setup` checks, and shows the command for anything missing.
- Some patience and some of your Claude allowance. *Five More Minutes*, 36 seconds, took about half an hour of drawing, not counting the person's own decisions, and would have cost about $9 at API prices.
  A smaller plan may reach its limit part way; the film folder keeps everything, so you can carry on later.

Claude cannot hear. It measures the sound and times it to the picture, but you are the one who listens.

## Your photo
Use one without people. Claude makes a clean copy first, without the place, date and phone that a photo carries, and blurs screens, names and brands. The film still shows your room, so look at it before you post it.

## chalk or chalk-shorts?
[chalk](https://github.com/OlixIgnacious/chalk) turns a checked source into narrated lessons and videos, and its `/chalk-short` makes a fact-checked Short. chalk-shorts makes cartoons. They
do not need each other.

## Licence
Code: Apache 2.0. Characters: CC BY 4.0. See [CREDITS.md](CREDITS.md).

## Working on it
`python -m pytest tests` with `engine/requirements.txt` and pytest installed. The examples must keep drawing exactly what they drew when they were approved.
