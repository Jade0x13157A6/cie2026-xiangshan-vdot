#!/bin/bash
set -euo pipefail
s=$(cd "$(dirname "$0")" && pwd)
cd "$RUN"
sha256sum "$s"/rtl/{multi.sv,span.sv} "$s"/tests/span*
for b in 128 256 512;do
 mkdir "$b"
 (cd "$b"
 python3 -B "$s/tests/span.py" "$b" >span.vec
 for p in 0 1;do
   iverilog -g2012 -s span_tb -DBITS="$b" -DPAR="$p" "$s/rtl/multi.sv" "$s/rtl/span.sv" "$s/tests/span_tb.sv" -o "span$p"
   vvp "span$p"
 done)
done
