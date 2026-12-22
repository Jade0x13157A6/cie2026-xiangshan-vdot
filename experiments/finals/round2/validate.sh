#!/bin/bash
set -euo pipefail
out=$(mktemp -d "$(realpath ../../..)/r2model.XXXXXXXX")
echo "$out"
src=${3:-../../../host.Q7NVEg}
rows=$1
count=$2
python3 -B round2/integrate.py "$src/$rows.c" "$count" all >"$out/$rows.c"
head -c "$((2048*count))" "$src/$rows-greedy-opt.bin" >"$out/$rows-greedy-opt.bin"
test "$(stat -c%s "$out/$rows-greedy-opt.bin")" = "$((2048*count))"
echo "$out" >"$out/path"
sha256sum "$out/$rows.c" "$out/$rows-greedy-opt.bin"
/usr/bin/time -p nice -n 15 python3 -B nemu.py "$out/path" "$rows"
