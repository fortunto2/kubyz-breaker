#!/bin/sh
# KUBYZ BREAKER: the public tree (fortunto2/kubyz-breaker) from this private checkout: the tracked files minus what
# is not ours to publish (LOAF's record breaks, Cyberworm's loops, the LOAF art) and minus the history.
# Usage: tools/public_export.sh DEST   (DEST is emptied of tracked content first, its .git kept)
set -eu
DEST=${1:?DEST}
SRC=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$DEST"; DEST=$(cd "$DEST" && pwd)   # (absolute: the copy runs from SRC)
EXCL='^docs/img/(banner|banner-light|screens|pads|kick|live|menus|card|loaf_breaker_card)\.png$|^breaks/(classics|cw|flexor|huge)/|^art/(loaf_breaker|loaf_lord)\.webp$|^art/egg_|^\.github/workflows/(loaf|loaftest|mutant|reorg|pages)\.yml$'
cd "$SRC"
git ls-files | grep -Ev "$EXCL" | while IFS= read -r f; do
  [ -f "$f" ] || continue          # (a submodule is a directory: added by the public repo itself)
  mkdir -p "$DEST/$(dirname "$f")"; cp -p "$f" "$DEST/$f"
done
# breaks.txt: only the kubyz lines and the comments (the others point at folders left out)
awk '/^[*-]/ && $2 !~ /^kubyz/ {next} {print}' breaks/breaks.txt > "$DEST/breaks/breaks.txt"
# the submodules (base, ...) as gitlinks: recorded in .gitmodules, fetched by the public repo's own checkout
cp .gitmodules "$DEST/.gitmodules"
echo "exported to $DEST: $(cd "$DEST" && find . -type f -not -path './.git/*' | wc -l) files"
