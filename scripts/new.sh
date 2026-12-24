#!/bin/sh
# new.sh <plugin root> <data folder> <film folder>: a folder that holds everything the film needs, engine included, so a later update cannot change it
root=$1 data=$2 film=$3
[ -d "$root/engine" ] && [ -n "$film" ] || { echo "usage: new.sh <plugin root> <data folder> <film folder>" >&2; exit 2; }
[ -x "$data/venv/bin/python" ] || { echo "chalk-shorts is not set up yet: run /chalk-shorts:setup" >&2; exit 1; }
[ -e "$film/py" ] && { echo "$film is a film already" >&2; exit 1; }
mkdir -p "$film/engine" && cp -R "$root/engine/chalkshorts" "$film/engine/" && rm -rf "$film/engine/chalkshorts/__pycache__" &&
printf '#!/bin/sh\n# Runs Python with this film'"'"'s own engine.\nPYTHONPATH="$(cd "$(dirname "$0")" && pwd)/engine" exec "%s/venv/bin/python" "$@"\n' "$data" > "$film/py" && chmod +x "$film/py" &&
printf 'out/\n__pycache__/\n' > "$film/.gitignore" && echo "$film is ready"
