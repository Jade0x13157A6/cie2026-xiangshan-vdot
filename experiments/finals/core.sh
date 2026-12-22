#!/bin/bash
set -euo pipefail
root=$(realpath ../../..)
source "$root/xs-env/env.sh"
run=$(mktemp -d "$root/core-pilot.XXXXXX")
echo "$run"
export AM_HOME="$run/amhome"
mkdir "$AM_HOME"
cp -a "$root"/xs-env/nexus-am/{Makefile*,am,libs,share,tools} "$AM_HOME/"
cp ../../software/final/apps/vdot-stories260k-rvvquant-final-2-r3/Makefile "$run/"
sed -i 's/^NAME = .*/NAME = pilot/' "$run/Makefile"
python3 "$1" "${@:2}" > "$run/main.c"
sha256sum "$run/main.c" "$1"
for f in /nix/store/*-riscv64-unknown-linux-gnu-*/bin/riscv64-unknown-linux-gnu-{gcc,ld,objdump,objcopy,ar,readelf}; do export PATH="$(dirname "$f"):$PATH"; done
riscv64-unknown-linux-gnu-gcc --version
make -C "$run" ARCH=riscv64-xs -j1
if [[ ${BUILD_ONLY:-0} == 1 ]]; then exit 0; fi
cd "$run"
timeout 200 "$NOOP_HOME/build/emu" -s 0 -C 90000 --diff "$NEMU_HOME/build/riscv64-nemu-interpreter-so" -i build/pilot-riscv64-xs.bin 2>&1 |tee run.log
grep -q 'HIT GOOD TRAP' run.log
