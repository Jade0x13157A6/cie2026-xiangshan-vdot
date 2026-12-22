#!/bin/bash
set -euo pipefail
export PDK=${R2_PDK:-$(head -1 round2/logs/pdk.log)}
export DBDIR=${R2_DB:-$(grep -m1 '^/.*r2phys\.' round2/logs/physical2.log)}
export WHICH=$1
export OMP_NUM_THREADS=1
test -e "$DBDIR/$WHICH.odb"
tool=$(echo /nix/store/*-openroad-26Q3/bin/openroad)
nice -n 15 "$tool" -no_init -no_splash -threads 1 -exit round2/timing.tcl
