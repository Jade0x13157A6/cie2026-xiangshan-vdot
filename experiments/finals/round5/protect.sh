#!/bin/bash
set -euo pipefail
root=$(realpath ../../..)
out=$(mktemp -d "$root/r5base.XXXXXXXX")
echo "$out"
sha256sum round4/archive.sha256
echo '0b5447e7a68753ce1792d393c0c1c78e9dcc1ef061728f4c9ba971a2b152e3b4  round4/archive.sha256'|sha256sum -c
sha256sum --quiet -c round4/archive.sha256
sha256sum --quiet -c round3/archive.sha256
python3 -B round4/verify.py
(cd "$root"/r4release.pFfpWbGp && sha256sum --quiet -c round4/archive.sha256)
(cd "$root"/r4base.hPnl0dHJ/tree && sha256sum --quiet -c ../files.sha256)
echo "R3 and R4 verified"
git rev-parse HEAD >"$out/head"
git status -sb >"$out/worktree"
files=()
for f in round4/logs/*/{perf2,kv6,kv16}/manifest.json; do
  test -f "$f" || continue
  files+=("$(basename "$(dirname "$(dirname "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["elf"])' "$f")")")")")
done
cd "$root"
p=cie2026-jade-vdot/experiments/finals
mkdir "$out/tree"
rsync -aR "$p/round4" "$p/round3" r3core.nf7hgw5e r3ref.al1h9bqm r3ppa.pEmG6zpO r4oracle.* r4op.* models/stories260K r2core.h79b0l4i/build/emu ppa.qc8DsO/fixed "${files[@]}" AGENTS.md FINAL_OPTIMIZATION.md "$out/tree/"
(cd "$out/tree";find . -type f -print0 |LC_ALL=C sort -z|xargs -0 sha256sum >../files.sha256)
sha256sum --quiet -c "$out/files.sha256"
du -sh "$out/tree"
wc -l "$out/files.sha256"
echo VERIFIED
