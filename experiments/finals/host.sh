#!/bin/bash
set -euo pipefail
out=$(mktemp -d "$PWD/../../../host.XXXXXX")
echo "$out"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
gcc --version | head -1
for n in 0 16; do
 python3 -B model.py "$n" "$1" >"$out/$n.c"
 for mode in fixed greedy; do
   opts=(-DHOST_TEST -O2 -ffp-contract=off -fno-fast-math)
   if [[ $mode == fixed ]]; then opts+=(-DFIXED);fi
   for v in orig opt; do
     f=$out/$n-$mode-$v
     flag=()
     if [[ $v == orig ]];then flag=(-DORIGINAL);fi
     gcc "${opts[@]}" "${flag[@]}" "$out/$n.c" -lm -o "$f"
     "$f" >"$f.bin"
     sha256sum "$f.bin"
   done
   cmp "$out/$n-$mode-orig.bin" "$out/$n-$mode-opt.bin"
 done
done
python3 -B - "$out" "$1" <<'PY'
import numpy as np,sys
from pathlib import Path
sys.path.insert(0,'../../scripts/final')
from stage4_stories_prepare import tokenizer
_,decode=tokenizer(Path('../../../models/stories260K/tok512.bin'))
for n in (0,16):
    z=np.fromfile(Path(sys.argv[1])/f'{n}-greedy-opt.bin',np.float32).reshape(-1,512)
    assert len(z)==int(sys.argv[2])
    ids=[1]+z.argmax(axis=1).tolist()
    print(n,ids,repr(decode(ids)))
PY
