#!/bin/bash
set -euo pipefail
export LIB=${LIB:-"$PWD/../../../r5final.20261222/round5/pdk/NangateOpenCellLibrary_typical.lib"}
if [[ -z ${STA_BIN:-} ]];then
 if command -v sta >/dev/null;then export STA_BIN=sta;else export STA_BIN=$(echo /nix/store/*-opensta*/bin/sta|cut -d' ' -f1);fi
fi
git rev-parse HEAD
date -Is
iverilog -V 2>&1 |sed -n '1p'
yosys -V
"$STA_BIN" -version
sha256sum round6/rtl/*.sv round6/tests/* round6/*.py round6/*.sh round6/constraints.tcl
bash round6/test.sh "$@"
python3 -B round6/ppa.py "${@:2}"
