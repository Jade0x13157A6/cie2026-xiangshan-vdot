#!/bin/bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
cd "$RUN"
for k in "${@:2}";do
 mkdir "k$k"
 (cd "k$k"
 echo "KIND=$k"
 file=byte_core
 if (( k>2 ));then file=multi;fi
 iverilog -g2012 -s tb -DKIND="$k" "$src/rtl/$file.sv" "$src/tests/tb.sv" -o tb
 python3 -B "$src/tests/gen.py" "$k" "$1" >vectors
 vvp tb)
done
