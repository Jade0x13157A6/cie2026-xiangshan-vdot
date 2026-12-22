#!/bin/bash
set -eu
b=$(mktemp -d)
echo "$b"
python3 extract.py > "$b/cone.sv"
verilator --version
verilator --cc --exe --build -j 1 --Mdir "$b/obj" "$b/cone.sv" "$PWD/check.cpp"
"$b/obj/Vcone" 256
"$b/obj/Vcone" 100000
"$b/obj/Vcone" 1 corner
