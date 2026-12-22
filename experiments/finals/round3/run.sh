#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
base=$(realpath ../../..)
dut=${DUT:-$base/xs-env/XiangShan/build/emu}
ref=$(head -1 round3/logs/ref2.log)/build/riscv64-nemu-interpreter-so
log=$(mktemp -d "$base/r3run.XXXXXXXX")
echo "$log"
echo "$dut $*"
if [[ "$1" == round3/supply.py && "$2" == 7 ]]; then CYCLES=440000; LIMIT=2400; fi
echo "seed=0 limit=${LIMIT:-650} cycles=${CYCLES:-200000}"
BUILD_ONLY=1 bash core.sh "$@" >"$log/build" 2>&1 || { tail -20 "$log/build";exit 1; }
d=$(grep -m1 "^$base/core-pilot\." "$log/build")
cd "$d"
sha256sum "$dut" "$ref" build/pilot-riscv64-xs.bin
timeout --foreground "${LIMIT:-650}" "$dut" -s 0 -C "${CYCLES:-200000}" --diff "$ref" -i build/pilot-riscv64-xs.bin >"$log/run" 2>&1 || { tail -20 "$log/run";exit 1; }
tail -17 "$log/run"
grep -q 'HIT GOOD TRAP' "$log/run"
grep -q 'Difftest enabled' "$log/run"
