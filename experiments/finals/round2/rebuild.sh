#!/bin/bash
# Invoke from experiments/finals. Always allocate new logs and an isolated RTL tree.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
out=$(mktemp -d "$PWD/round2/logs/rebuild.XXXXXXXX")
echo "$out"
(cd ../../..;sha256sum -c finals-snapshot/bin.sha)
sha256sum candidate.patch round2/{elaborate,modules,lower,build}.py >"$out/sources.sha"
python3 round2/elaborate.py --overlay-only >"$out/elab.log" 2>&1
d=$(head -1 "$out/elab.log")
python3 round2/modules.py "$d" >"$out/modules.log" 2>&1
guarded(){
 local tag=$1 pid
 shift
 setsid "$@" >"$out/$tag.log" 2>&1 &
 pid=$!
 sleep 1
 python3 round2/guard.py "$pid" >"$out/$tag.guard"
 wait "$pid"
}
guarded lower nice -n 10 python3 round2/lower.py "$d"
guarded build bash round2/build.sh "$out/elab.log"
bash round2/regression.sh "$d/build/emu" >"$out/check.log" 2>&1
