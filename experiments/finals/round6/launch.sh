#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tag=$1;shift
d=$(mktemp -d "$PWD/round6/logs/$tag.XXXXXXXX")
printf '%q ' "$@" >"$d/command"
cat >"$d/run.sh" <<'EOT'
#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export RUN=$(dirname "$0")
echo $$ >"$RUN/pid"
date -Is >"$RUN/start"
trap 'echo $? >"$RUN/status";date -Is >"$RUN/end"' EXIT
source "$RUN/command" >"$RUN/log" 2>&1
EOT
tmux new-session -d -s "shanhai6-${d##*/}" -c "$PWD" "bash '$d/run.sh'"
echo "$d"
