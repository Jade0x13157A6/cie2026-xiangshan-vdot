#!/bin/bash
# Secondary tests. Recheck the runner-up to disambiguate adjacency in the reverse sweep.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
out=$(mktemp -d "$PWD/round3/logs/extra.XXXXXXXX")
echo "$out"
guarded(){
 local tag=$1 pid
 shift
 setsid nice -n 10 "$@" >"$out/$tag.log" 2>&1 &
 pid=$!
 sleep 1
 python3 round2/guard.py "$pid" >"$out/$tag.guard"
 wait "$pid"
}
guarded swg env IMAGES=round3/logs/swg-image.log bash round3/measure.sh ../../../r2core.h79b0l4i/build/emu swg
guarded u16 bash round3/measure.sh "$(head -1 round3/logs/overlay.log)/build/emu" u16
