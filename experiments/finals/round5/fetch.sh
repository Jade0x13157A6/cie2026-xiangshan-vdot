#!/bin/bash
# Optional network provision, only for a new local directory. Does not publish changes.
set -euo pipefail
export GIT_TERMINAL_PROMPT=0
pkg=$(cd "$(dirname "$0")" && pwd)
target=$(realpath -m "$1")
mkdir "$target"
git -C "$target" init -q
git -C "$target" remote add origin https://github.com/OpenXiangShan/xs-env.git
rev=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["xs-env"])' "$pkg/patches/upstream/pins.json")
git -C "$target" fetch --no-tags --depth=1 origin "$rev"
git -C "$target" checkout --detach "$rev"
git -C "$target" submodule update --init --jobs 1 --depth 1 XiangShan NEMU nexus-am DRAMsim3
git -C "$target/XiangShan" submodule update --init --jobs 1 --depth 1 rocket-chip yunsuan difftest huancun fudian utility coupledL2 openLLC src/main/resources/aia
git -C "$target/XiangShan/rocket-chip" submodule update --init --jobs 1 --depth 1 hardfloat cde
git -C "$target/XiangShan/openLLC" submodule update --init --jobs 1 --depth 1 openNCB
git -C "$target/DRAMsim3" submodule update --init --jobs 1 --depth 1 ext/SuperLU_MT_3.1
for d in softfloat/repo nanopb;do
 if [[ $d == nanopb ]];then url=nanopb/nanopb;rev=e49c19c5ca9e933f3acbcb9b80dfd1d448630b79
 else url=ucb-bar/berkeley-softfloat-3;rev=a0c6494cdc11865811dec815d5c0049fba9d82a8;fi
 dep="$target/NEMU/resource/$d"
 mkdir -p "$dep"
 git -C "$dep" init -q
 git -C "$dep" fetch --depth 1 --no-tags "https://github.com/$url.git" "$rev"
 git -C "$dep" checkout --detach "$rev"
done
