set -eu
pkg=$(realpath "$(dirname "$0")")
export NEMU_HOME=$(realpath "$1")
sha256sum "$NEMU_HOME/build/riscv64-nemu-interpreter-so"
cd "$RUN"
python3 -B "$pkg/replay.py" "$pkg/artifacts" transition
