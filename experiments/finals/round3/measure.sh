#!/bin/bash
set -euo pipefail
base=$(realpath ../../..)
dut=$(realpath "$1")
ref=$(head -1 round3/logs/ref2.log)/build/riscv64-nemu-interpreter-so
img=$(head -1 "${IMAGES:-round3/logs/images.log}")/$2.bin
log=$(mktemp -d "$base/r3trial.XXXXXXXX")
echo "$log"
cd "$log"
sha256sum "$dut" "$ref" "$img"
echo "$dut -s 0 -C 850000 --diff $ref -i $img"
timeout --foreground 6000 "$dut" -s 0 -C 850000 --diff "$ref" -i "$img" >run 2>&1 || { tail -16 run;exit 1; }
tail -17 run
grep -q 'HIT GOOD TRAP' run
grep -q 'Difftest enabled' run
