#!/bin/bash
set -euo pipefail
out=$(mktemp -d "$(realpath ../../..)/r3ppa.XXXXXXXX")
echo "$out"
d=$(head -1 round3/logs/overlay.log)
file=$d/build/vdot-csa/VIAluFix.v
sha256sum "$file"
python3 -B ../../scripts/final/stage4_final_ppa_matched.py --root ../../.. --input . --output "$out/pair" --extra-only --extra "pair=$file"
