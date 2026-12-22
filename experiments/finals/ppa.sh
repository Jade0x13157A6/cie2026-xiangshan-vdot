#!/bin/bash
set -eu
out=$(mktemp -d "$PWD/../../../ppa.XXXXXX")
echo "$out"
rtl(){ echo "$(head -1 "${RTL_LOG_DIR:-logs}/$1.log")/build/vdot-csa/VIAluFix.v"; }
python3 ../../scripts/final/stage4_final_ppa_matched.py --root ../../.. \
 --input ../../results/stage4/vialufix-hybrid-20261128-202048 --output "$out/map" \
 --extra original="$(rtl original)" \
 --extra dense_csa=../../../csa-analysis/generated-rtl/VIAluFix_csa.v \
 --extra sparse=../../results/vdot-s24/chisel-fastsel-ppa/VIAluFix.pre-fastsel.v \
 --extra fixed="$(rtl fix)" --extra isolate="$(rtl isolate)"
python3 - "$out/map" <<'PY'
import collections,json,sys
from pathlib import Path
for f in sorted(Path(sys.argv[1]).glob('*.mapped.json')):
    cnt=collections.Counter(c['type'] for c in json.loads(f.read_text())['modules']['VIAluFix']['cells'].values())
    print(f.name,'FF',sum(v for k,v in cnt.items() if 'DFF' in k),json.dumps(cnt,sort_keys=True))
PY
