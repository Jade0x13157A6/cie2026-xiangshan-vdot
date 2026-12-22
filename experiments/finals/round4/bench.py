"""Decode microbenchmark windows in issue order. Include all samples."""
from pathlib import Path
import statistics as st,re,sys,csv,collections
def windows(p):
    data=(p/'run').read_text()
    assert (p/'PASS').exists() and 'HIT GOOD TRAP' in data
    values=[list(map(int,l.split())) for l in data.splitlines() if re.fullmatch(r'\d+(?: +\d+)+',l)]
    tag=p.name
    if tag=='ops':
        assert len(values)==9
        for i,(m,r,a,s,b) in enumerate(values):
            assert m==(i+i//3)%3
            yield 'rope',i,['seg','rg2','rg4'][m],r,a
            yield 'swiglu',i,['orig','sw4','sw2'][m],s,b
    elif tag=='narrow':
        assert len(values)==18
        for i,(k,m,c,t) in enumerate(values):yield 'quant'+['64','172'][k],i%9,['orig','n4','n8'][m],c,t
    elif tag=='short':
        assert len(values)==16
        for n,i,c,t in values:yield 'short'+str(n),i,'across' if i in (1,2) else 'pair',c,t
    elif tag=='heads':
        assert len(values)==24
        for n,i,c,t in values:yield 'heads'+str(n),i,'pair' if i in (1,2) else 'base',c,t
    else:
        modes=['loop','rvloop','rv1','rv2']+(['keep','zero'] if tag[-1]=='4' else []) if tag.startswith('resident') else ['u16','fu8','fu16','fu4']+(['fu64'] if tag[-1]=='4' else [])+['rvf','rv16']
        names=modes+modes[::-1]
        assert len(names)==len(values)
        for i,c,t in values:yield tag,i,names[i],c,t
if __name__=='__main__':
    rows=[row for arg in sys.argv[2:] for row in windows(Path(arg))]
    with Path(sys.argv[1]).open('x') as out:
        w=csv.writer(out)
        w.writerow(['test','window','mode','cycles','minstret'])
        w.writerows(rows)
    for tag in dict.fromkeys(r[0] for r in rows):
        groups=collections.defaultdict(list)
        for t,i,m,c,n in rows:
            if t==tag:groups[m].append(c)
        print(tag,[(m,s,st.median(s)) for m,s in groups.items()])
