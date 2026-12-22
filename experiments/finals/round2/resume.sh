#!/bin/bash
set -euo pipefail
export PDK=${R2_PDK:-$(head -1 round2/logs/pdk.log)}
export DBDIR=${R2_DB:-$(grep -m1 '^/.*r2phys\.' round2/logs/physical2.log)}
export OMP_NUM_THREADS=2
tool=$(echo /nix/store/*-openroad-26Q3/bin/openroad)
out=$(mktemp -d "$(realpath ../../..)/r2drt.XXXXXXXX")
echo "$out"
sha256sum "$DBDIR/global.odb" "$DBDIR/route.guide"
{
 echo 'set p $::env(PDK)'
 sed -n '/^read_liberty/,/^set_propagated_clock/p' round2/timing.tcl |sed 's/\$::env(WHICH).odb/global.odb/'
 echo 'set_routing_layers -signal metal2-metal10 -clock metal4-metal10'
 sed -n '/^detailed_route/,$p' round2/physical.tcl |sed 's/-or_seed 20261220/-or_seed 0 -verbose 1/'
} >"$out/resume.tcl"
cd "$out"
exec /usr/bin/time -v -o resource.txt nice -n 15 "$tool" -no_init -no_splash -threads 2 -exit resume.tcl
