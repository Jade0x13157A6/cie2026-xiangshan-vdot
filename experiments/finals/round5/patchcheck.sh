#!/bin/bash
set -euo pipefail
out=$(mktemp -d "$PWD/../../../.r5clean.XXXXXXXX")
out=$(realpath "$out")
echo "$out"
python3 -B round5/clean.py ../../../xs-env "$out/pair" pair
python3 -B round5/clean.py ../../../xs-env "$out/fixed" fixed
