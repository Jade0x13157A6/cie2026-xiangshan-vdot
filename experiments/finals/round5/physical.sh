#!/bin/bash
set -euo pipefail
export PKG=$(cd "$(dirname "$0")" && pwd)
export PDK=$(realpath "${PDK:?point to Nangate45 directory}")
(cd "$PDK";sha256sum -c "$PKG/pdk.sha")
export STAGE=$1
tool=$(command -v "${OPENROAD:-openroad}")
"$tool" -version
shift
for VARIANT in "$@"; do
 export VARIANT
 mkdir "$RUN/$VARIANT"
 (cd "$RUN/$VARIANT"
 sha256sum "$PKG/artifacts/net/$VARIANT.sta.v" "$PKG/physical.tcl" "$PKG/constraints.tcl"
 /usr/bin/time -v -o resource.txt "$tool" -no_init -no_splash -threads 1 -exit "$PKG/physical.tcl" >openroad.log 2>&1 || { tail -12 openroad.log;exit 1; }
 tail -6 openroad.log)
done
