#!/bin/bash
# New scratch directories only. Replay frozen classifier without re-opening the holdout.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
dir=$(mktemp -d "$(realpath ../../..)/r2replay.XXXXXXXX")
echo "$dir"
bash host.sh 128 >"$dir/host.log" 2>&1
export R2_HOST=$(head -1 "$dir/host.log")
python3 round2/capture.py >"$dir/trace.log"
export R2_TRACE=$(head -1 "$dir/trace.log")
python3 round2/quality.py screen >"$dir/screen.log"
freeze=$(awk '$1=="frozen"{print $2}' "$dir/screen.log")
cmp round2/logs/choice.json "$freeze/choice.json"
python3 round2/deploy.py "$freeze" 3 >"$dir/deploy.log"
export R2_DEPLOY3=$(head -1 "$dir/deploy.log")
python3 round2/forward_check.py >"$dir/forward.log"
python3 round2/epilogue.py check >"$dir/epi.log"
python3 round2/single.py >"$dir/single.log"
python3 round2/check_gemv.py 0 1 2 3 4 5 6 7 >"$dir/gemv.log"
printf 'export R2_HOST=%q R2_TRACE=%q R2_DEPLOY3=%q\n' "$R2_HOST" "$R2_TRACE" "$R2_DEPLOY3" >"$dir/inputs.sh"
grep -h 'NEMU PASS\|linear bytes\|NEMU GEMV PASS' "$dir"/*.log
