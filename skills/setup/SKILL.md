---
name: setup
description: Checks this computer for what chalk-shorts needs (Python, Cairo, ffmpeg), installs its own Python packages, and draws a test picture. Use before the first film, or when a chalk-shorts command fails to start.
---

# Set up chalk-shorts

1. Run `sh "${CLAUDE_PLUGIN_ROOT}/scripts/setup.sh" "${CLAUDE_PLUGIN_ROOT}" "${CLAUDE_PLUGIN_DATA}" check`. It changes nothing and lists what is missing.
2. If something is missing, show the person the one command it prints for their system and what it installs, and ask before running it. If it needs an administrator
   password, they run it themselves.
3. Run the same script with `install` in place of `check`, in the background, since a slow connection can take minutes. It puts the Python packages in the plugin's own data folder, about 100 MB, and draws a test picture.
4. Show the test picture. If it is there, setup is done.

Drawing needs Opus 5.6 or newer, which the animator agent asks for by itself. The person's own session can be on any model.
