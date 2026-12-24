---
name: photo
description: Turns a person's own photo of a table, desk, shelf, kitchen or windowsill into a short vertical film with a cartoon character living in it, hiding behind the real things and using them. Use when someone shares a photo and wants it animated, brought to life, or a character put in it. Not for retouching photos, or for photos of people.
argument-hint: "[photo file] [an idea, if there is one]"
---

# A cartoon in their photo

This is the make skill with a photograph for a stage. The same rules hold: the `chalk-shorts:animator` agent does all the drawing, one stage at a time; you talk with the person; nothing is rendered without a yes.
If `${CLAUDE_PLUGIN_DATA}/venv` does not exist, follow the setup skill first.

1. **The photo.** Look at it. If there is a person in it, or no surface to stand on, say so kindly and say what kind of photo works. Say what you would blur: screens, names, brands, papers.
2. **Pitch.** Three ideas made of what is really in the picture, 20 to 38 seconds. **Wait for a choice.** Then
   `sh "${CLAUDE_PLUGIN_ROOT}/scripts/new.sh" "${CLAUDE_PLUGIN_ROOT}" "${CLAUDE_PLUGIN_DATA}" "shorts/<name>"`, and write the story to its `idea.md`, saying that the look is a photo.
3. **The map.** Animator: clean the photo, trace what the story needs, and make `check.png`. Show it, and ask whether the outlines and the blurring are right. **Wait for a yes.**
4. **Stills, storyboard, music and timing, render**: go on as in `${CLAUDE_PLUGIN_ROOT}/skills/make/SKILL.md`, from its Stills step.

Remind the person, before they post it, that their room will be public.
