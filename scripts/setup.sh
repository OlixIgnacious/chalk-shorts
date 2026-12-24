#!/bin/sh
# setup.sh <plugin root> <data folder> check|install
root=$1 data=$2 what=${3:-check}
[ -d "$root/engine" ] && [ -n "$data" ] || { echo "usage: setup.sh <plugin root> <data folder> check|install" >&2; exit 2; }
missing=""
need() { if command -v "$1" >/dev/null 2>&1; then echo "ok       $1"; else echo "MISSING  $1"; missing="$missing $2"; fi; }
py=""
for p in python3.13 python3.12 python3.11 python3; do
  command -v $p >/dev/null 2>&1 && $p -c 'import sys; sys.exit(not (3, 11) <= sys.version_info[:2] < (3, 15))' 2>/dev/null && { py=$p; break; }
done
if [ -n "$py" ]; then echo "ok       $($py --version)"; else echo "MISSING  Python 3.11 or newer"; missing="$missing python"; fi
need ffmpeg ffmpeg
need ffprobe ffmpeg
need pkg-config pkg-config
need cc compiler
if pkg-config --exists cairo 2>/dev/null; then echo "ok       cairo $(pkg-config --modversion cairo)"; else echo "MISSING  cairo"; missing="$missing cairo"; fi
if [ -n "$missing" ]; then
  echo
  case "$(uname -s)" in
    Darwin) echo "Install with:  brew install ffmpeg pkg-config cairo python@3.12"; echo "(a missing compiler comes from: xcode-select --install; Homebrew is at https://brew.sh)";;
    Linux) if command -v apt-get >/dev/null 2>&1; then echo "Install with:  sudo apt-get install -y ffmpeg pkg-config libcairo2-dev build-essential python3-dev python3-venv"
           elif command -v dnf >/dev/null 2>&1; then echo "Install with:  sudo dnf install -y ffmpeg pkgconf cairo-devel gcc python3-devel"
           else echo "Install ffmpeg, pkg-config, the cairo headers, a C compiler and Python 3.11+ with your package manager."; fi;;
    *) echo "This system has not been tested. chalk-shorts runs on macOS and Linux.";;
  esac
  exit 1
fi
[ "$what" = install ] || { [ -x "$data/venv/bin/python" ] && echo "ok       Python packages" || echo "to do    Python packages: run this again with install"; exit 0; }
mkdir -p "$data" || exit 1
echo "downloading the Python packages, about 60 MB; on a slow connection this takes a few minutes"
if command -v uv >/dev/null 2>&1; then
  { [ -x "$data/venv/bin/python" ] || uv venv -q --python "$(command -v "$py")" "$data/venv"; } && uv pip install --python "$data/venv/bin/python" -r "$root/engine/requirements.txt"
else
  { [ -x "$data/venv/bin/python" ] || "$py" -m venv "$data/venv"; } && "$data/venv/bin/python" -m pip install --disable-pip-version-check --progress-bar off -r "$root/engine/requirements.txt"
fi || { echo "The packages did not install; the reason is above. Running this again carries on from here." >&2; exit 1; }
PYTHONPATH="$root/engine" PYTHONDONTWRITEBYTECODE=1 "$data/venv/bin/python" - "$data/test-picture.png" <<'PY'
import sys
from PIL import Image
from chalkshorts import Canvas, brush, develop, shade, toon, wash
c = Canvas()
wash(c, .5, .75), shade(c, 540, 1300, 260), brush(c, "READY!", 540, 520, 170, 40, rot=-4, bounce=10)
toon(c, "bear", 540, 1300, 1.2, eye="shut", mouth="gape", near=(-190, -420, 30, "open"), far=(220, -430, -30, "open"))
Image.fromarray(develop(c, 1)).save(sys.argv[1])
print("ready:", sys.argv[1])
PY
