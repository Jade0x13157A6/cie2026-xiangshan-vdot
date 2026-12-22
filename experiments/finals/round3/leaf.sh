#!/bin/bash
set -euo pipefail
out=$(mktemp -d "$PWD/round3/logs/leaf.XXXXXXXX")
echo "$out"
export PYTHONDONTWRITEBYTECODE=1 IMAGES=round3/logs/leaf-images.log
dut=$(head -1 round3/logs/overlay.log)/build/emu
python3 round3/leaf_check.py round3/logs/leaf-build.log
test "$(grep -c AM_steps round3/logs/leaf-pc.log)" = 4
setsid nice -n 10 bash round3/measure.sh "$dut" rv16 >"$out/rv16.log" 2>&1 &
rv=$!
sleep 1
python3 round2/limited.py bash round3/measure.sh "$dut" u16 >"$out/u16.log" 2>&1 &
acc=$!
python3 round2/guard.py "$rv" >"$out/rv16.guard"
wait "$rv"
wait "$acc"
