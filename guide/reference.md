# Reading a reference video

The aim is to understand why the clip works, and to separate what was seen from what was guessed.

## Getting it
- **A file** (their own clip, or a screen recording): measure it. `PYTHONPATH="${CLAUDE_PLUGIN_ROOT}/engine" "${CLAUDE_PLUGIN_DATA}/venv/bin/python" -m chalkshorts.reference <file> <folder>`
  writes `sheet.png`, `motion.png` and `reference.json`. Look at both pictures. The cuts are estimates: a flash or a very fast move can count as one.
- **A link**: with a browser tool, open the page, read the title and caption, and look at the video itself. Pause it and step to at least eight moments across its whole
  length, with two of them a tenth of a second apart to see how it moves. In a carousel, make sure it is the slide they linked to. Close the tab afterwards.
- **No browser, a login wall, or a video that will not play**: ask for a screen recording. Do not guess from the link, and do not download the video with a ripping tool.

A caption is the maker's claim. "8 fps" in a caption is not a measurement; write it down as the caption's.

## What to write in `reference.md`
- **Seen or measured**: length and shape; shots and how long they last; drawings a second; camera; palette; material, line and light; how characters move; where words sit.
- **Sound**: how loud, where it hits, whether cuts land on it. From a link nobody has heard it, so say so.
- **Why it works**: the first second, the one idea, the change, the ending.
- **Guessed**: anything not in the pictures.
- **Take**: three to five things to carry over, such as pace, scale, light, or the shape of the joke.
- **Leave**: the characters, the story, the words, the music and any logo. The film is original.

## What to tell the person
Five short lines: what it is, what makes it work, what you would take, what you would do differently, and what you could not see or hear. Ask which part they
like most: people often mean one thing in a clip, and it may not be the obvious one. If the clip is in a look chalk-shorts does not have yet, say that here.
