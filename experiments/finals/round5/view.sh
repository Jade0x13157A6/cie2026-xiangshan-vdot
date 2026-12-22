set -eu
pkg=$(realpath "$(dirname "$0")")
export QT_QPA_PLATFORM=offscreen
export DB=$(realpath "$1")
cd "$RUN"
sha256sum "$DB"
"$OPENROAD" -no_init -threads 1 -no_splash -exit "$pkg/view.tcl"
