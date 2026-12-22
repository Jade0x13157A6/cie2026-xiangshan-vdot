"""Cross-check new execution evidence, keeping any differences in a separate CSV."""
from audit import *
root=Path(sys.argv[1])
rows=[]
for mode in ('rv2','zero','old','swg','u16'):
    for idx in (range(1,4) if mode in ('rv2','zero') else [0]):
        name=(str(idx)+'-' if idx else '')+mode
        w=windows(root/name/'rtl.log')
        assert [x[:2] for x in w]==[(0,403),(1,407)]
        rows.append((mode,idx,sum(x[2] for x in w),sum(x[3] for x in w)))
save(root,'rerun','mode trial cycles minstret',rows)
for n in (6,16):
    ref=windows(e/'rtl16.log')[:n]
    w=windows(root/f'diff{n}'/'rtl.log')
    assert [x[:2] for x in w]==[x[:2] for x in ref]
for row in csv.DictReader(open(e/'results.csv')):
    assert {(c,i) for m,_,c,i in rows if m==row['mode']}=={(int(row['cycles_med']),int(row['ins_med']))},row['mode']
print('PASS new runs vs frozen counters and sequences')
