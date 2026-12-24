# Reading a reference video

The aim is to understand why the clip works, and to separate what was seen from what was guessed.

## Getting it
- **A file** (their own clip, or a screen recording): measure it. `PYTHONPATH="${CLAUDE_PLUGIN_ROOT}/engine" "${CLAUDE_PLUGIN_DATA}/venv/bin/python" -m chalkshorts.reference <file> <folder>`
  writes `sheet.png`, `motion.png` and `reference.json`. Look at both pictures. The cuts are estimates: a flash or a very fast move can count as one.
- **A link**: with a browser tool that can run JavaScript, open the page, read the title and caption, and take the video itself in hand. In a carousel, take the slide they linked to: usually the one that is playing.
  ```js
  window.V = [...document.querySelectorAll("video")].find(v => !v.paused) || document.querySelector("video");
  window.go = async t => { V.pause(); V.currentTime = t; await new Promise(r => { V.addEventListener("seeked", r, { once: true }); setTimeout(r, 1500) }); return V.currentTime };
  await go(0.1)
  ```
  Step to at least eight moments spread over `V.duration`, first and last included, and take a zoomed picture of each. Watching it play and taking a picture now and then is not enough: it misses the cuts and the ending.
  Then measure two seconds of it inside the page, without saving anything:
  ```js
  const c = Object.assign(document.createElement("canvas"), { width: 72, height: 90 }), x = c.getContext("2d", { willReadFrequently: true }), g = [];
  for (let i = 0; i < 48; i++) { await go(1 + i / 24 + .005); x.drawImage(V, 0, 0, 72, 90); g.push(x.getImageData(0, 0, 72, 90).data.slice()) }
  JSON.stringify(g.slice(1).map((a, i) => +(a.reduce((s, v, k) => s + Math.abs(v - g[i][k]), 0) / a.length).toFixed(2)))
  ```
  A change on every third number is 8 drawings a second, every second one 12, every one 24; a number ten times the others is a cut. If the page does not allow it, say it was not measured. Close the tab afterwards.
- **No browser, a login wall, or a video that will not play**: ask for a screen recording. Do not guess from the link, and do not download the video with a ripping tool.

A caption is the maker's claim. "8 fps" in a caption is not a measurement; write it down as the caption's.

## What to write in `reference.md`
- **What happens**, second by second, in one line each. Write this first: it is what gets missed.
- **Seen or measured**: length and shape; shots and how long they last; drawings a second; camera; palette; material, line and light; how characters move; where words sit.
- **Sound**: how loud, where it hits, whether cuts land on it. From a link nobody has heard it, so say so.
- **Why it works**: the first second, the one idea, the change, the ending.
- **Guessed**: anything not in the pictures.
- **Take**: three to five things to carry over, such as pace, scale, light, or the shape of the joke.
- **Leave**: the characters, the story, the words, the music and any logo. The film is original.

## What to tell the person
Five short lines: what it is, what makes it work, what you would take, what you would do differently, and what you could not see or hear. Ask which part they
like most: people often mean one thing in a clip, and it may not be the obvious one. If the clip is in a look chalk-shorts does not have yet, say that here.
