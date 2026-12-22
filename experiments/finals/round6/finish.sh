#!/bin/bash
set -euo pipefail
export STA_BIN=${STA_BIN:-$(command -v sta || echo /nix/store/*-opensta*/bin/sta)}
sha256sum round6/{pair_timing.py,report.py,span.sh}
python3 -B round6/pair_timing.py "$1" "$2"
python3 -B round6/report.py "$1" "$2" "$RUN" "$RUN/data"
echo P1-SAVED
bash round6/span.sh
