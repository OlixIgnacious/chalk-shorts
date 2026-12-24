---
name: make
description: Makes a hand-made animated Short, Reel or seamless loop, with its own cast, music and timing, in 1930s rubber hose, cut paper or Indian matchbox print. Use when someone wants a cartoon, an animated story, a looping animation, a new cartoon character, or something in the spirit of an animated clip they share. Not for narrated lessons, slides, captions, or editing footage.
argument-hint: "[an idea, a mood, or a reference video]"
---

# Make an animated Short

You talk with the person; the `chalk-shorts:animator` agent draws, always on Opus. Hand it one stage at a time with the Agent tool, giving it the film folder, the
stage, and what the person said in their own words. For the next stage or a fix, continue the same agent if you can, or start it again: the folder holds the whole state.
It may work in the background, for ten minutes or more: tell the person so, and when it reports, look at
its pictures yourself before you show them. If a session ended half way, the folder has everything; carry on from the stage it had reached.
If it replies that it needs a newer model, tell the person that Opus 5.6 or newer is not available to their account, and stop there. Do not draw the film yourself.

If `${CLAUDE_PLUGIN_DATA}/venv` does not exist, follow the setup skill first.

## 1. The reference, if there is one
Read `${CLAUDE_PLUGIN_ROOT}/guide/reference.md` and follow it. It ends with a few lines to the person on what you understood. Wait for them to agree or correct you.

## 2. The look
Suggest one, with a reason, and name the others in a line. The animator needs to be told which.
- **Rubber hose** (`guide/rubber-hose.md`): black and white, 1930s. Fast physical comedy, bending arms, silly faces. The default for a gag.
- **Cut paper** (`guide/paper.md`): colour, slower, a narrator's short lines. Night, seasons, weather, bedtime, big and small.
- **Matchbox** (`guide/matchbox.md`): Indian matchbox labels on a shop shelf. Somebody climbing from picture to picture; Hindi lettering.
- **Their own photo**: that is the photo skill.

If they want a **loop**, it is 8 to 10 seconds, one movement that ends where it began, and no twist; the paper guide has the rules, for every look. If they want **their own character**, do `guide/characters.md` before the pitch.

## 3. Pitch
Offer three ideas, two or three lines each, with a length. One small want, one thing in the way, a twist on the last beat; readable with the sound off, 30 to 38
seconds. If they came with a finished idea, tighten that one instead. **Wait for a choice.**

Then make the folder, in the person's own project:
`sh "${CLAUDE_PLUGIN_ROOT}/scripts/new.sh" "${CLAUDE_PLUGIN_ROOT}" "${CLAUDE_PLUGIN_DATA}" "shorts/<name>"`, and write the story to its `idea.md`, in at most ten lines.

## 4. Stills
Animator: three key pictures, the funniest among them. Show them. **Wait for a yes or changes.**

## 5. Storyboard
Animator: every shot, 10 to 15 pictures on one sheet with a line and a time under each. Show it. **Wait for a yes or changes.**

## 6. Music and timing
Animator: the score, the `CUE` times, and the moving film as a sheet of small frames. Show the sheet and play the sound file; ask how the sound feels, because nobody
but the person has heard it. **Ask before rendering, and wait for a yes.**

## 7. Render
Animator: the video. Then look at the sheet and the finished file yourself before saying it is done: length, sound present, first second clear. Give the person the
`-upload.mp4` to post and say where the master is.

A correction is worth keeping. When they point out something odd, have the animator fix it everywhere it occurs, not only where they saw it.

Do not draw characters that belong to somebody else, or real brands. Offer an original in the same spirit.
