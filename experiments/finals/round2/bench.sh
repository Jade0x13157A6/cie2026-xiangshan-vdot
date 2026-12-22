#!/bin/bash
# Keep the functional simulator separate from the active build. One two-step guest at a time.
set -euo pipefail
export CYCLES=1050000 LIMIT=6600
for m in dense mixed;do
 f=round2/logs/feedback-$m.log
 test ! -e "$f"
 while [ "$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)" -lt 3400000 ];do sleep 8;done
 python3 round2/limited.py bash round2/run.sh round2/forward.py "$m" 2 >"$f" 2>&1
done
