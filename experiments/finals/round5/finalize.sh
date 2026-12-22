#!/bin/bash
set -euo pipefail
stage=$(realpath "$1")
dest=$(realpath -m "$2")
mkdir "$dest"
mkdir "$dest/round5"
pkg="$dest/round5"
# First release candidate failed on a line count in run.sh. Reuse its immutable
# payload, changing only the entry script and its manifest entry.
for file in "$stage"/*;do
 case "${file##*/}" in run.sh|archive.sha256) continue;;esac
 cp -a --reflink=auto "$file" "$pkg/"
done
cp round5/run.sh "$pkg/"
cd "$pkg"
awk '$2 != "run.sh"' "$stage/archive.sha256" > "$RUN/unchanged"
{ cat "$RUN/unchanged";sha256sum run.sh; }|LC_ALL=C sort -k2 > archive.sha256
python3 -B lint_release.py .
bash run.sh linkage "$RUN/linkage"
sha256sum archive.sha256
wc -l archive.sha256
du -sh .
