"""Validate all cold boots, compare variants only inside a single build."""
from runner import *
import csv,statistics,re,collections
def measure(p):
    assert (p/'PASS').exists() and (p/'exit').read_text().strip()=='0'
    sums=(p/'images.sha256').read_text().splitlines()
    for line in sums:
        h,f=line.split('  ')
        assert sha(f)==h
    paths=[Path(l.split('  ')[1]) for l in sums]
    assert paths[:2]==[core,ref]
    m=paths[2].stem
    d=paths[2].parent
    meta=json.loads((d/'manifest.json').read_text())
    assert meta['binaries'][m]==sha(paths[2])
    s=(p/'run').read_text()
    assert all(x in s for x in ('Difftest enabled','HIT GOOD TRAP','Seed=0 '))
    rows=[list(map(int,t)) for t in re.findall(r'mode=(\d+) pos=(\d+) token=(\d+) cycles=(\d+) ins=(\d+)',s)]
    n=meta['steps']
    assert len(rows)==n and [t[1] for t in rows]==list(range(n))
    assert [t[2] for t in rows]==list(map(int,(first(r/'logs/oracle.log')/'tokens').read_text().split()))[:n]
    assert all(t[0]==list(meta['binaries']).index(m) for t in rows)
    return d,m,rows
def total(p):
    d,m,rows=measure(p)
    assert len(rows)==2
    return sum(t[3] for t in rows)
def trials(root):return sorted(p.parent for p in root.glob('??-*/PASS'))
def report(out,final,pilots):
    rows=[];images=set();modes=[]
    for group in [*pilots,final]:
        assert (group/'status').read_text().strip()=='0'
        for p in trials(group):
            d,m,z=measure(p)
            images.add(d)
            assert len(z)==2
            c,i=map(sum,zip(*(t[3:] for t in z)))
            is_final=group==final
            if is_final:modes.append(m)
            rows.append(['alternate' if is_final else 'pilot',str(p),m,z[0][3],z[1][3],c,z[0][4],z[1][4],i])
    assert len(images)==1 and len(modes)==6 and modes[:2]*3==modes and modes[0].startswith('rv') and not modes[1].startswith('rv')
    by=collections.defaultdict(list)
    for row in rows:
        if row[2] not in modes or row[0]=='alternate':by[row[2]].append((row[5],row[8]))
    assert set(['old','swg','u16',*modes])<=set(by)
    stats=[]
    for m,vs in by.items():
        stats.append([m,len(vs)]+[f(x) for x in zip(*vs) for f in (min,statistics.median,max)])
    fastest=min((x for x in stats if x[0].startswith('rv')),key=lambda x:x[3])
    best=min((x for x in stats if not x[0].startswith('rv')),key=lambda x:x[3])
    assert [fastest[0],best[0]]==modes[:2]
    base=fastest[3]
    for name,cols,table in [('windows','phase path mode cycles0 cycles1 cycles ins0 ins1 minstret',rows),('results','mode N cycles_min cycles_med cycles_max ins_min ins_med ins_max',stats)]:
        with (out/(name+'.csv')).open('x') as f:
            w=csv.writer(f)
            w.writerow(cols.split()+['speedup'])
            for row in table:
                rec=row+[round(base/row[5 if name=='windows' else 3],6)]
                if name=='results':print(*rec)
                w.writerow(rec)
if __name__=='__main__':report(*map(Path,sys.argv[1:3]),list(map(Path,sys.argv[3:])))
