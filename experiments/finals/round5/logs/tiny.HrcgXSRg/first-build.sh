#!/bin/bash
set -eo pipefail
pkg=$(cd "$(dirname "$0")" && pwd)
source "$(realpath "$1")/env.sh"
set -u
out=$(realpath "$2")
shift 2
if ! command -v riscv64-unknown-linux-gnu-gcc >/dev/null;then
 for f in /nix/store/*-riscv64-unknown-linux-gnu-*/bin/riscv64-unknown-linux-gnu-{gcc,ld,objdump,objcopy,ar,readelf}; do
  if test -x "$f";then export PATH="$(dirname "$f"):$PATH";fi
 done
fi
gcc --version
riscv64-unknown-linux-gnu-gcc --version
for case in "$@";do
 if [[ $case == nemu ]];then
    test ! -e "$NEMU_HOME/configs/shanhai_defconfig"
    cp "$pkg/patches/nemu.config" "$NEMU_HOME/configs/shanhai_defconfig"
    make -C "$NEMU_HOME" __NOT_DEFINED=1 -j1 shanhai_defconfig
    diff <(grep '^CONFIG_' "$pkg/patches/nemu.config"|sort) <(grep '^CONFIG_' "$NEMU_HOME/.config"|sort)
    make -C "$NEMU_HOME" __NOT_DEFINED=1 -j1
    sha256sum "$NEMU_HOME/build/riscv64-nemu-interpreter-so"
    continue
 fi
 d="$out/$case"
 mkdir "$d"
 cp "$pkg/src/Makefile" "$d"
 case "$case" in
  transition) python3 -B "$pkg/src/transition.py" >"$d/main.c";;
  perf2|kv6|kv16) gzip -dc "$pkg/src/$case.c.gz" >"$d/main.c";;
  *) exit 2;;
 esac
 make -C "$d" ARCH=riscv64-xs -j1
 if [[ $case != transition ]];then python3 -B "$pkg/images.py" "$case" "$d";fi
done
