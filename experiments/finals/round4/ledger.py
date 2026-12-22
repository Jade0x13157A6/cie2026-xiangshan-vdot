"""Derive allocation, software comparison, trace and generation evidence from raw logs."""
from score import *
logs=r/'logs'
stage=logs/'pilot.X4QFkZ8J'
choose=logs/'select.G1rgBvAm'
controls=logs/'controls.HhoniIDX'
final=logs/'alternate.zzsKF9BV'
gen=logs/'greedy.K1xWZqtl'
images=logs/'freeze.ktOOGuGh/perf2'
def write_csv(name,cols,rows):
    with (logs/name).open('x') as out:
        w=csv.writer(out)
        w.writerow(cols.split())
        w.writerows(rows)
def first_stage():
    rows=[]
    for p in trials(stage):
        d,m,z=measure(p)
        assert d==logs/'whole.LkVRVEgd/perf2'
        c,i=map(sum,zip(*(t[3:] for t in z)))
        rows.append([m,z[0][3],z[1][3],c,z[0][4],z[1][4],i])
    assert len(rows)==5
    base=next(row[3] for row in rows if row[0]=='rv2')
    write_csv('stage.csv','mode c0 c1 cycles i0 i1 minstret ratio', [row+[round(base/row[3],6)] for row in rows])
def feedback():
    assert (gen/'status').read_text().strip()=='0'
    mode=(gen/'selection').read_text().splitlines()[1]
    out=[]
    for n in (6,16):
        p=gen/f'steps{n}'
        d,m,rows=measure(p/('01-'+mode))
        assert m==mode and len(rows)==n and d==gen/f'kv{n}'
        assert json.loads((d/'manifest.json').read_text())['check_kv']
        for k in ('rv2',mode):
            lines=(p/(k+'.audit')).read_text().splitlines()
            assert lines[-1].startswith('PASS all logits')
            audit=[json.loads(line.split(' ',2)[2]) for line in lines if line.startswith('position ')]
            assert len(audit)==n
            for i,t in enumerate(rows):
                assert audit[i].get('across',0)==(5 if 1<=i<8 else 0)
                assert audit[i].get('pair',0)==(20 if i>=8 else 0)
                if k==mode:out.append([n,i,1 if not i else rows[i-1][2],*t[2:],audit[i]['steps'],audit[i].get('across',0),audit[i].get('pair',0)])
    write_csv('feedback.csv','length position input output cycles minstret NEMU_steps across pair',out)
def traffic():
    rows=[]
    for m in ['rv16','rv2','old','swg','u16','keep','zero']:
        p=images.parent/(m+'.audit')
        s=json.loads(next(l.split(' ',2)[2] for l in p.read_text().splitlines() if l.startswith('position 0 ')))
        # Count vector load instructions, not load micro-ops, cache lines or memory transactions.
        blocks=222 if m not in ('old','swg') else 444
        activation=16448 if m.startswith('rv') else 688 if m in ('keep','zero') else 4112 if blocks==444 else 2056
        weights=16448 if m=='rv16' else 32896 if m=='old' else 4112 if m=='swg' else 2056
        scales=222 if m in ('rv2','keep','zero') else 0
        assert s['vload']==weights+scales+(0 if m.startswith('rv') else activation)
        rows.append([m,blocks,weights,activation,1 if m.startswith('rv') else 8,scales,s['vload'],s['vstore'],s['vset'],s.get('dot',0),s['gemv'],s['steps']])
    write_csv('traffic.csv','mode tiles weight_vload activation_load bytes_each_activation scale_vload vector_load vector_store vector_config custom_dot kernel_instructions full_step0',rows)
if __name__=='__main__':
    for action in sys.argv[1:]:
        dict(stage=first_stage,feedback=feedback,traffic=traffic,results=lambda:report(logs,final,[choose,controls]))[action]()
