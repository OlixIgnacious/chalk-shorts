---
name: make
description: Makes a hand-drawn animated Short or Reel, 30 to 38 seconds and vertical, as a funny 1930s-style cartoon with its own cast, music and timing. Use when someone wants a cartoon, animated story, or hand-made animation, or wants something in the spirit of an animated clip they share. Not for narrated lessons, slides, captions, or editing footage.
argument-hint: "[an idea, a mood, or a reference video]"
---

# Make an animated Short

You talk with the person; the `chalk-shorts:animator` agent draws, always on Opus. Hand it one stage at a time with the Agent tool, giving it the film folder, the
stage, and what the person said in their own words. For the next stage or a fix, continue the same agent if you can, or start it again: the folder holds the whole state.
If it replies that it needs a newer model, tell the person that Opus 5.6 or newer is not available to their account, and stop there. Do not draw the film yourself.

If `${CLAUDE_PLUGIN_DATA}/venv` does not exist, follow the setup skill first.

## 1. The reference, if there is one
Read `${CLAUDE_PLUGIN_ROOT}/guide/reference.md` and follow it. It ends with a few lines to the person on what you understood. Wait for them to agree or correct you.

## 2. Pitch
Offer three ideas, two or three lines each, with a length. One small want, one thing in the way, a twist on the last beat; readable with the sound off, 30 to 38
seconds. If they came with a finished idea, tighten that one instead. **Wait for a choice.**

Then make the folder, in the person's own project:
`sh "${CLAUDE_PLUGIN_ROOT}/scripts/new.sh" "${CLAUDE_PLUGIN_ROOT}" "${CLAUDE_PLUGIN_DATA}" "shorts/<name>"`, and write the story to its `idea.md`, in at most ten lines.

## 3. Stills
Animator: three key pictures, the funniest among them. Show them. **Wait for a yes or changes.**

## 4. Storyboard
Animator: every shot, 10 to 15 pictures on one sheet with a line and a time under each. Show it. **Wait for a yes or changes.**

## 5. Music and timing
Animator: the score, the `CUE` times, and the moving film as a sheet of small frames. Show the sheet and play the sound file; ask how the sound feels, because nobody
but the person has heard it. **Ask before rendering, and wait for a yes.**

## 6. Render
Animator: the video. Then look at the sheet and the finished file yourself before saying it is done: length, sound present, first second clear. Give the person the
`-upload.mp4` to post and say where the master is.

A correction is worth keeping. When they point out something odd, have the animator fix it everywhere it occurs, not only where they saw it.

Do not draw characters that belong to somebody else, or real brands. Offer an original in the same spirit.
