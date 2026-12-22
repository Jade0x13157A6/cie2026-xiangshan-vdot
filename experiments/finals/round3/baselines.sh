#!/bin/bash
# Called after the legacy Difftest pilot succeeds. At most one background simulation.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
fixed=../../../r2core.h79b0l4i/build/emu
export DUT=$(realpath "$fixed")
out=$(mktemp -d "$PWD/round3/logs/controls.XXXXXXXX")
echo "$out"
grep -q 'HIT GOOD TRAP' round3/logs/legacy.log
for n in 8 128;do
 LIMIT=1800 CYCLES=100000 python3 round2/limited.py bash round3/run.sh round3/attention.py "$n" >"$out/head$n.log" 2>&1
done
for mode in old sw rv16;do
 python3 round2/limited.py bash round3/measure.sh "$DUT" "$mode" >"$out/$mode.log" 2>&1
done
