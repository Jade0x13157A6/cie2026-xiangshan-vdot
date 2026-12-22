"""Decode the archived round-2 fixed-core ODB export, independent of the current pair trial."""
from post import *
base=pkg/'evidence/legacy'
out=Path(sys.argv[1])
out.mkdir(exist_ok=True)
assert digest(pkg/'artifacts/net/fixed.sta.v') in (base/'physical2.log').read_text()
t=(base/'timing-global.log').read_text()
r=t.split('Startpoint:')[2]
(out/'global.max.rpt').write_text('Startpoint:'+r)
(out/'global.cells').write_bytes((base/'global.cells').read_bytes())
pins=draw(out,'global',out/'10-r2-fixed-path.svg','Round 2 | fixed | global routing | setup path')
a=stats('fixed','R2-global',*cells(out/'global.cells'))
save(out,'legacy','design stage cells DFF total_um2 comb_um2 seq_um2 core_um2 util_pct CLKBUF CLKBUF_um2',[a])
print(a,len(pins),pins[:2],pins[-2:])
