#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
p=$(dirname "$0")
echo "$$" > "$p/worker.pid"
trap 'echo "$?" >"$p/status"' EXIT
source "$p/exec" >"$p/worker.log" 2>&1
