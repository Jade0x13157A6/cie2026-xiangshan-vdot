#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
python3 -B - <<'PY'
import os,json,shutil
from pathlib import Path
w=Path(os.environ['RUN'])/'mini'
for k in json.loads(Path('round7/data/candidate.json').read_text()):
    root=Path(os.environ['N']) if k.startswith('NEMU/') else Path(os.environ['X'])
    (w/k).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/k.split('/',1)[1],w/k)
PY
python3 -B round7/apply.py "$RUN/mini"
export R7="$RUN/mini"
gcc --version|head -1
iverilog -V 2>/dev/null|sed -n 1p
python3 -B round7/tests/unit.py
iverilog -g2012 -s Test -o "$RUN/control" round6/rtl/byte_core.sv round7/tests/control.sv
(cd "$RUN" && vvp control)
python3 -B round7/tests/generate.py |cmp - round7/tests/main.c
echo 'guest regenerate PASS'
riscv64-unknown-elf-gcc --version|head -1
sed 's/^#include <klib.h>/extern int printf(const char *, ...);/' round7/tests/main.c >"$RUN/guest.c"
riscv64-unknown-elf-gcc -O2 -ffreestanding -march=rv64gcv_zba -mabi=lp64d -fno-tree-vectorize -c "$RUN/guest.c" -o "$RUN/guest.o"
riscv64-unknown-elf-objdump -d "$RUN/guest.o" >"$RUN/guest.dis"
grep -q d22081d7 "$RUN/guest.dis"
echo 'guest object only PASS'
