#!/bin/bash
set -eu
d=$(head -1 "$1")
out=$(mktemp -d)
echo "$out"
python3 profile.py "$d/0.c" >"$out/profile.c"
for v in orig opt; do
 opts=()
 if [[ $v == orig ]];then opts=(-DORIGINAL);fi
 gcc -DHOST_TEST -DFIXED -O2 -ffp-contract=off -fno-fast-math "${opts[@]}" "$out/profile.c" -lm -o "$out/$v"
 for n in 1 2 3; do
   echo "$v $n host_ns"
   "$out/$v" >"$out/$v.bin"
   cmp "$out/$v.bin" "$d/0-fixed-opt.bin"
 done
done
