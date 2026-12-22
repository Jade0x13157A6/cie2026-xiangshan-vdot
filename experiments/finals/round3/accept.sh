#!/bin/bash
# Trigger after round3/resume.sh and seven original-ISA tests complete successfully.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
export DUT="$(head -1 round3/logs/overlay.log)/build/emu"
export LIMIT=1600 CYCLES=300000
out=$(mktemp -d "$PWD/round3/logs/screen.XXXXXXXX")
echo "$out"
guarded(){
 local tag=$1 pid
 shift
 echo "$tag" >&2
 setsid nice -n 10 "$@" >"$out/$tag.log" 2>&1 &
 pid=$!
 sleep 1
 python3 round2/guard.py "$pid" >"$out/$tag.guard"
 wait "$pid"
}
for p in trap regs issue; do guarded "$p" bash round3/run.sh round3/check.py "$p";done
guarded K bash round3/run.sh round3/supply.py 1
guarded W1 bash round3/run.sh round3/supply.py 4
for spec in Q:0 W2:6 CLS:7;do
 guarded "${spec%:*}" bash round3/run.sh round3/supply.py "${spec#*:}"
done
python3 round3/pick.py "$out" >"$out/pick.log"
winner=$(awk '$1=="pair"{print $2}' "$out/pick.log")
test -n "$winner"
guarded "$winner" bash round3/measure.sh "$DUT" "$winner"
guarded rv16 bash round3/measure.sh "$DUT" rv16
for n in 8 128;do guarded soft$n bash round3/run.sh round3/soft.py "$n";done
