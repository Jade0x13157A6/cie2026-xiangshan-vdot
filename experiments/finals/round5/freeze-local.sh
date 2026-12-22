#!/bin/bash
set -euo pipefail
export LC_ALL=C.UTF-8
dest=$(realpath -m "$1")
python3 -B round5/bundle.py "$dest" "$2" "$3"
cd "$dest/round5"
python3 -B lint_release.py .
bash run.sh info "$RUN/entry"
bash run.sh linkage "$RUN/linkage"
