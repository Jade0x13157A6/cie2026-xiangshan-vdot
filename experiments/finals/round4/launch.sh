#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
tag=$1
shift
root=$(mktemp -d "$PWD/round4/logs/$tag.XXXXXXXX")
echo "$root"
session=shanhai-r4-${root##*/}
printf '%q ' "$@" "$root" >"$root/exec"
cat >"$root/start.sh" <<'EOT'
#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
p=$(dirname "$0")
echo "$$" > "$p/worker.pid"
trap 'echo "$?" >"$p/status"' EXIT
source "$p/exec" >"$p/worker.log" 2>&1
EOT
tmux new-session -d -s "$session" -c "$PWD" "bash '$root/start.sh'"
