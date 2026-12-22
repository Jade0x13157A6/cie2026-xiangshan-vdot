#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
export DUT="$(head -1 round3/logs/overlay.log)/build/emu"
export LIMIT=1350 CYCLES=180000
out=$(mktemp -d "$PWD/round3/logs/refine.XXXXXXXX")
echo "$out"
guarded(){
 local tag=$1 pid
 shift
 echo "$tag"
 setsid nice -n 10 "$@" >"$out/$tag.log" 2>&1 &
 pid=$!
 sleep 1
 python3 round2/guard.py "$pid" >"$out/$tag.guard"
 wait "$pid"
}
for idx in 4 6;do guarded "mat$idx" bash round3/run.sh round3/writeback.py "$idx";done
python3 round3/refine.py "$out" >"$out/scores"
m=$(tail -1 "$out/scores")
if [[ "$m" == pipe16 ]];then echo "retain";exit 0;fi
python3 round3/nemu.py round3/writeback.py model "$m" >"$out/guest.log" 2>&1
BUILD_ONLY=1 bash core.sh round3/writeback.py model "$m" >"$out/model.log" 2>&1
python3 round3/output_image.py "$out/model.log" "$m" >"$out/image.log" 2>&1
export IMAGES="$out/image.log"
python3 round3/replay.py "$m" >"$out/pc.log" 2>&1
guarded "$m" bash round3/measure.sh "$DUT" "$m"
