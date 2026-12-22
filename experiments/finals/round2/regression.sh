#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
base=$(realpath ../../..)
dut=$(realpath "$1")
ref=$base/xs-env/NEMU/build/riscv64-nemu-interpreter-so
test -x "$dut" && test "$dut" != "$base/xs-env/XiangShan/build/emu"
dir=$(mktemp -d "$base/r2check.XXXXXXXX")
echo "$dir"
sha256sum "$dut" "$ref"
(cd "$base";sha256sum -c finals-snapshot/bin.sha)
fail=0
for spec in 'trap.py corner' 'trap.py regular' 'trap.py metadata' 'trap.py vm' 'regs.py 128' 'branch.py' 'attention.py 8';do
 read -ra argv <<<"$spec"
 name=${spec// /-}
 BUILD_ONLY=1 bash core.sh "${argv[@]}" >"$dir/$name.build" 2>&1
 work=$(grep -m1 "^$base/core-pilot\." "$dir/$name.build")
 (cd "$work"; timeout 230 "$dut" -s 0 -C 90000 --diff "$ref" -i build/pilot-riscv64-xs.bin) >"$dir/$name.log" 2>&1 || fail=1
 grep -q 'HIT GOOD TRAP' "$dir/$name.log" && grep -q 'Difftest enabled' "$dir/$name.log" || fail=1
 echo "$name"
 tail -9 "$dir/$name.log"
done
exit "$fail"
