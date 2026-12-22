#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
out=$(mktemp -d "$PWD/round3/logs/build.XXXXXXXX")
echo "$out"
guarded(){
 local tag=$1 pid
 shift
 setsid "$@" >"$out/$tag.log" 2>&1 &
 pid=$!
 sleep 1
 python3 round2/guard.py "$pid" >"$out/$tag.guard"
 wait "$pid"
}
d=$(head -1 round3/logs/overlay.log)
if [[ ${1:-} != build ]];then guarded lower nice -n 10 python3 round3/lower.py "$@";fi
guarded build bash round3/build.sh round3/logs/overlay.log
sha256sum "$d/build/emu"
bash round2/regression.sh "$d/build/emu" >"$out/check.log" 2>&1
