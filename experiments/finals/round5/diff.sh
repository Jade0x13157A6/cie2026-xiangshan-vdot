#!/bin/bash
set -euo pipefail
d=$(realpath "$1")
ref=$(realpath "$2")
emu=$(realpath "$3")
case_name=$4
dest=$5
mkdir "$dest"
cd "$dest"
case "$case_name" in
 transition) bin="$d/transition/build/pilot-riscv64-xs.bin";if [[ -f $d/transition.bin ]];then bin="$d/transition.bin";fi;cap=90000;;
 perf2) bin="$d/perf2/${6:-zero}.bin";cap=900000;;
 kv6) bin="$d/kv6/zero.bin";cap=1500000;;
 kv16) bin="$d/kv16/zero.bin";cap=3000000;;
 *) exit 2;;
esac
sha256sum "$bin" "$ref"
loader=()
if [[ -n ${SHANHAI_LIBS:-} ]];then
 loader=("$SHANHAI_LIBS/ld-linux-x86-64.so.2" --inhibit-rpath '' --inhibit-cache --library-path "$SHANHAI_LIBS")
fi
"${loader[@]}" "$emu" -s 0 -C "$cap" --diff "$ref" -i "$bin" 2>&1 |tee rtl.log
grep -q 'Difftest enabled' rtl.log
grep -q 'HIT GOOD TRAP' rtl.log
if [[ $case_name == transition ]];then grep -q 'R5 ALL FIVE PASS' rtl.log;fi
