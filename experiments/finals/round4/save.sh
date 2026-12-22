#!/bin/bash
set -euo pipefail
cd ../../..
out=$(mktemp -d "$PWD/r4base.XXXXXXXX")
echo "$out"
printf 'pid=%s\n' "$$" > "$out/status"
trap 'echo "exit=$?" >> "$out/status"' EXIT
sha256sum -c finals-snapshot/bin.sha
repo=cie2026-jade-vdot
rel=$repo/experiments/finals
(cd "$rel"; sha256sum -c --quiet round3/archive.sha256)
mkdir "$out/tree"
git -C "$repo" rev-parse HEAD >"$out/HEAD"
git -C "$repo" status --short --branch >"$out/worktree"
paths=(r3* r2core.h79b0l4i/build/emu r2check.HjfWkYY4 ppa.qc8DsO/fixed host.Q7NVEg models/stories260K core-pilot.xVbMSo finals-snapshot "$repo"/software/final "$repo"/scripts/final "$repo"/patches/final "$repo"/results/stage4/final-ppa-matched/gate-pilot "$rel" AGENTS.md FINAL_OPTIMIZATION.md)
for f in "$rel"/round3/logs/*build*.log;do
 x=$(grep -m1 "^$PWD/core-pilot\." "$f" || true);if test -d "$x";then paths+=("${x#"$PWD/"}");fi
done
paths+=("$(basename "$(head -1 "$rel"/round2/logs/trace.log)")")
printf '%s\n' "${paths[@]}" >"$out/sources"
rsync -aR --exclude=round4 "${paths[@]}" "$out/tree/"
(cd "$out/tree";find . -type f -print0 |LC_ALL=C sort -z|xargs -0 sha256sum >../files.sha256)
sha256sum --quiet -c "$out/files.sha256"
(cd "$out/tree/$rel";sha256sum -c --quiet round3/archive.sha256)
du -sh "$out/tree"
wc -l "$out/files.sha256"
echo VERIFIED
