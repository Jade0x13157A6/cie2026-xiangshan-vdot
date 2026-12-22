#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export RUN=$(dirname "$0")
echo $$ >"$RUN/pid"
date -Is >"$RUN/start"
trap 'echo $? >"$RUN/status";date -Is >"$RUN/end"' EXIT
source "$RUN/command" >"$RUN/log" 2>&1
