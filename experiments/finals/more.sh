#!/bin/bash
set -eu
out=$(mktemp -d "$PWD/../../../ppa.XXXXXX")
echo "$out"
rtl(){ echo "$(head -1 "${RTL_LOG_DIR:-logs}/$1.log")/build/vdot-csa/VIAluFix.v"; }
for name in "$@"; do
 case "$name" in
 dense_csa) file=../../../csa-analysis/generated-rtl/VIAluFix_csa.v ;;
 fixed) file=$(rtl fix) ;;
 sparse) file=../../results/vdot-s24/chisel-fastsel-ppa/VIAluFix.pre-fastsel.v ;;
 *) file=$(rtl "$name") ;;
 esac
 python3 ../../scripts/final/stage4_final_ppa_matched.py --root ../../.. --input . \
 --output "$out/$name" --extra-only --extra "$name=$file"
done
