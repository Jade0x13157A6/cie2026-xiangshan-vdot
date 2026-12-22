"""Non-destructive report of available checkpoints. No missing metrics filled in."""
from post import *
base=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(exist_ok=True)
rows=[]
for v in ['fixed','pair']:
    for tag in ['floor','placed','tree','cts','global']:
        d=base/v
        if tag=='floor' and v=='pair' and not (d/'floor.odb').exists() and len(sys.argv)>3:d=Path(sys.argv[3])
        if (d/(tag+'.odb')).exists():
            rows.append(stats(v,tag,*cells(d/(tag+'.cells'))))
            print(rows[-1])
            if tag in ('placed','global'):
                draw(d,tag,out/f'10-{v}-{tag}.svg',f'{v} | VIAluFix | {tag} | OpenROAD 26Q3')
save(out,'checkpoints','design stage cells DFF total_um2 comb_um2 seq_um2 core_um2 util_pct CLKBUF CLKBUF_um2',rows)
