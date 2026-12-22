#!/bin/bash
# Finish only after all emulators exited. Work from experiments/finals.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
for d in round4/logs/{greedy.K1xWZqtl,eight.jLWcikro,alternate.zzsKF9BV,select.G1rgBvAm,controls.HhoniIDX}; do
  test "$(cat "$d/status")" = 0
done
python3 -B round4/verify.py
sha256sum --quiet -c round3/archive.sha256
(cd ../../.. && sha256sum --quiet -c finals-snapshot/bin.sha)
test ! -e round4/archive.sha256
find round4 -type f ! -name archive.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > round4/archive.sha256
sha256sum --quiet -c round4/archive.sha256
wc -l round4/archive.sha256
