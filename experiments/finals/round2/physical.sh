#!/bin/bash
set -euo pipefail
export PDK=${R2_PDK:-$(head -1 round2/logs/pdk.log)}
manifest=$(realpath round2/pdk.sha)
(cd "$PDK";sha256sum -c "$manifest") >&2
export NET=$(realpath ../../../ppa.qc8DsO/fixed/fixed.sta.v)
export STAGE=$1
export OMP_NUM_THREADS=1
dir=$(mktemp -d "$(realpath ../../..)/r2phys.XXXXXXXX")
echo "$dir"
cp round2/physical.tcl "$dir"
tool=$(echo /nix/store/*-openroad-26Q3/bin/openroad)
cd "$dir"
sha256sum "$NET" physical.tcl
"$tool" -version
exec /usr/bin/time -v -o resource.txt nice -n 15 "$tool" -no_init -no_splash -threads 1 -exit physical.tcl
