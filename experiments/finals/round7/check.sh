#!/bin/bash
set -eu
export NEMU_HOME="$R7/NEMU"
# Rebase the copied dependency files, keeping object timestamps.
python3 - <<'PY'
import os,re,pathlib
p=pathlib.Path(os.environ['NEMU_HOME'])
for f in (p/'build').rglob('*.d'):
    t=f.read_text()
    s=re.sub(r'/[^\s:]*?/r3ref\.[a-zA-Z0-9]+/',str(p)+'/',t)
    if t!=s:f.write_text(s)
PY
touch "$NEMU_HOME"/src/isa/riscv64/instr/rvv/{decode,vcompute}.h
make -C "$NEMU_HOME" __NOT_DEFINED=1 -j1
sha256sum "$NEMU_HOME/build/riscv64-nemu-interpreter-so"
python3 -B round7/compile.py
