#!/bin/bash
set -euo pipefail
script=$(realpath round3/build.py)
dir=$(head -1 "$1")
shift
test -d "$dir"
cd ../../../xs-env
nice -n 10 nix --extra-experimental-features "nix-command flakes" develop --offline --no-write-lock-file -c python3 "$script" "$dir" "$@"
