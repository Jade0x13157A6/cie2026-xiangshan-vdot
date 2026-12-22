#!/bin/bash
# This directory is self-contained. Run from any directory, always in a new output tree.
set -euo pipefail
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
pkg=$(cd "$(dirname "$0")" && pwd)
sub=${1:-quick}
if [[ "$sub" == help || "$sub" == --help ]];then
 echo "Usage: bash run.sh {info|quick|linkage|reference|frozen|patch|build|full|map|physical} NEW_OUTPUT [see README.md]"
 exit 0
fi
if [[ -n ${2:-} ]];then out=$(realpath -m "$2");else out="$(mktemp -d)/r5-$sub";fi
if [[ $out == "$pkg" || $out == "$pkg/"* ]];then echo "Use a fresh output directory outside round5";exit 2;fi
mkdir "$out"
printf 'Output %s\n' "$out"
printf '%q ' "$0" "$@" >"$out/command"
date -Is >"$out/start"
trap 'echo $? >"$out/status";date -Is >"$out/end"' EXIT
exec > >(tee "$out/log") 2>&1
export RUN=$out
export PDK=${PDK:-$pkg/pdk}
verify(){
 if [[ -f $pkg/archive.sha256 ]];then (cd "$pkg";sha256sum --quiet -c archive.sha256);fi
 python3 -B "$pkg/audit.py" "$out/data" "${extra[@]}"
 if [[ -f $PDK/NangateOpenCellLibrary_typical.lib ]];then
   python3 -B "$pkg/ppa.py" "$PDK/NangateOpenCellLibrary_typical.lib" "$out/data"
   for csv in mapped hist delta power;do cmp "$out/data/$csv.csv" "$pkg/data/$csv.csv";done
 else cp "$pkg"/data/{mapped,power}.csv "$out/data/";fi
 python3 -B "$pkg/plots.py" "$out/data" "$out/plots"
}
extra=()
case $sub in
info)
 cat "$pkg/evidence/results.csv"
 cat "$pkg/data/mapped.csv"
 cat "$pkg/data/coverage.csv";;
quick) verify;;
linkage)
 libs="$pkg/runtime/lib"
 for file in "$pkg/runtime/pair-emu" "$pkg/runtime/fixed-emu" "$pkg/runtime/NEMU/build/riscv64-nemu-interpreter-so";do
   "$libs/ld-linux-x86-64.so.2" --inhibit-rpath '' --inhibit-cache --library-path "$libs" --list "$file" | tee "$out/${file##*/}.deps"
 done
 python3 - "$out" "$libs" <<'PYLINK'
import re,sys
from pathlib import Path
root,lib=map(Path,sys.argv[1:])
expected={p.name for p in lib.iterdir() if p.name!='ld-linux-x86-64.so.2'}
for name in ['pair-emu','fixed-emu','riscv64-nemu-interpreter-so']:
    lines=(root/(name+'.deps')).read_text().splitlines()
    got=set()
    for line in lines:
        if '=>' not in line:continue
        origin,target=line.split('=>',1)
        path=Path(re.sub(r'\s+\(0x[0-9a-fA-F]+\)$','',target.strip())).resolve(strict=True)
        assert path.parent==lib and path.name==Path(origin.strip()).name,line
        got.add(path.name)
    needed=expected if name.endswith('-emu') else {'libc.so.6','libgcc_s.so.1','libstdc++.so.6'}
    assert needed<=got,(name,needed-got)
    print('PASS package-local ELF dependencies',name,len(got))
PYLINK
 ;;
reference)
 bash "$pkg/standalone.sh" "${NEMU_HOME:-$pkg/runtime/NEMU}";;
frozen)
 which_core="${3:-pair}"
 test "$which_core" = pair || test "$which_core" = fixed
 base="${4:-perf2}"
 mode="${5:-zero}"
 case "$base:$mode" in
    perf2:zero|perf2:swg|perf2:rv2|perf2:old|perf2:u16|kv6:zero|kv16:zero|transition:zero) ;;
    *) echo 'Unsupported case';exit 2;;
 esac
 if [[ $which_core == fixed ]];then
    case "$base:$mode" in perf2:swg|perf2:old|perf2:rv2) ;; *) echo 'Requires VDOT2ACC';exit 2;;esac
 fi
 export NOOP_HOME="$out/$which_core"
 mkdir -p "$NOOP_HOME/build"
 if [[ $which_core == pair ]];then cp "$pkg/reference/constantin.txt" "$NOOP_HOME/build/";fi
 if [[ -z ${EMU:-} ]];then export SHANHAI_LIBS="$pkg/runtime/lib";fi
 emu="${EMU:-$pkg/runtime/$which_core-emu}"
 ref="${NEMU_HOME:-$pkg/runtime/NEMU}/build/riscv64-nemu-interpreter-so"
 bash "$pkg/diff.sh" "$pkg/artifacts" "$ref" "$emu" "$base" "$out/diff" "$mode";;
patch|build|full)
 src=$(realpath "${3:?pass xs-env git checkout as third argument}")
 options=()
 if [[ $sub == full ]];then options+=(--hardware);fi
 python3 -B "$pkg/clean.py" "$src" "$out/pair" pair "${options[@]}"
 python3 -B "$pkg/clean.py" "$src" "$out/fixed" fixed
 if [[ $sub == patch ]];then exit 0;fi
 bash "$pkg/build.sh" "$out/pair" "$out" transition perf2 kv6 kv16 nemu
 export NEMU_HOME="$out/pair/NEMU"
 ref="$NEMU_HOME/build/riscv64-nemu-interpreter-so"
 cd "$out"
 python3 -B "$pkg/replay.py" "$pkg/artifacts" transition |tee transition.audit
 for arg in perf2/rv2 perf2/zero kv6/zero kv16/zero;do
   python3 -B "$pkg/replay.py" "$out/${arg%/*}" "${arg#*/}" |tee "${arg%/*}/${arg#*/}.audit"
 done
 if [[ $sub == build ]];then exit 0;fi
 cd "$out/pair"
 nix develop -c bash -ec 'source ./env.sh
   cd "$NOOP_HOME"
   mill -i xiangshan.runMain top.VdotCsaMain --config KunminghuV2Config
   for target in sim-verilog emu;do
     make "$target" CONFIG=KunminghuV2Config RELEASE=1 EMU_THREADS=2 EMU_TRACE=fst JVM_XMX="${JVM_XMX:-16G}" -j1
   done'
 export NOOP_HOME="$out/pair/XiangShan"
 emu="$NOOP_HOME/build/emu"
 bash "$pkg/diff.sh" "$out" "$ref" "$emu" transition "$out/directed"
 extra=("$out/directed/rtl.log")
 verify
 for i in 1 2 3;do
   for mode in rv2 zero;do bash "$pkg/diff.sh" "$out" "$ref" "$emu" perf2 "$out/$i-$mode" "$mode";done
 done
 for mode in old swg u16;do bash "$pkg/diff.sh" "$out" "$ref" "$emu" perf2 "$out/$mode" "$mode";done
 for n in 6 16;do bash "$pkg/diff.sh" "$out" "$ref" "$emu" "kv$n" "$out/diff$n";done
 python3 -B "$pkg/check_runs.py" "$out"
 ;;
map)
 args=()
 for f in "$pkg"/artifacts/rtl/*.v;do n=${f##*/};args+=(--extra "${n%.v}=$f");done
 python3 -B "$pkg/map.py" --lib "$PDK/NangateOpenCellLibrary_typical.lib" --output "$out/map" "${args[@]}"
 python3 -B "$pkg/energy.py" --root "$out/map" --cases 128;;
physical)
 bash "$pkg/physical.sh" global fixed pair
 python3 -B "$pkg/post.py" "$out" "$out/results";;
*) echo 'info | quick | linkage | reference | frozen | patch | build | full | map | physical';exit 2;;
esac
