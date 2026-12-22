"""Offline cross-checks for the archived third-round measurements. No simulation."""
from pathlib import Path
import csv,re,sys,subprocess,hashlib,math
root=Path('round3')
logs=root/'logs'
raw=logs/'raw'
def check(ok,why):
    if not ok:raise RuntimeError(why)
runs=list(raw.rglob('*.log'))
check(len(runs)==32,'missing raw runs')
for f in runs:
    s=f.read_text()
    check(all(z in s for z in ('Difftest enabled','HIT GOOD TRAP','Seed=0 ')),f)
    check(s.count('HIT GOOD TRAP')==1 and 'HIT BAD' not in s,f)
print(len(runs),'Difftest programs with seed 0')
for exe,path in (('report','full.csv'),('traffic','traffic.csv')):
    s=subprocess.check_output([sys.executable,'-B',str(root/(exe+'.py'))])
    check(s==(logs/path).read_bytes(),path)
rows=list(csv.DictReader((logs/'full.csv').open()))
check(len(rows)==11,'missing model run')
for r in rows:
    cycles=int(r['cycle0'])+int(r['cycle1'])
    check(cycles==int(r['cycles']),r)
    check(int(r['instret0'])+int(r['instret1'])==int(r['instret']),r)
    check(abs(int(r['matched_RVV_cycles'])/cycles-float(r['matched_ratio']))<0.00000051,r)
x=min(rows,key=lambda r:int(r['cycles']))
check((x['core'],x['kernel'])==('pair','u16'),'re-evaluate selection')
print(len(rows),'full windows. Fastest',x['cycles'],'cycles and',x['matched_ratio'],'x')
for label in ['K','Q','W1','W2','CLS']:
    d=next(raw.glob('screen.*-'+label+'.log')).read_text()
    vals=[tuple(map(int,m)) for m in re.findall(r'^(\d+) (\d+) (\d+)$',d,re.M)]
    check([x[0] for x in vals]==list(range(20)),label)
    pick=next(logs.glob('screen.*/pick.log')).read_text()
    xs=[tuple(map(int,l.split()[2:])) for l in pick.splitlines() if l.startswith(label+' ')]
    check(xs==[vals[j][1:]+vals[19-j][1:] for j in range(10)],label)
print('5 shape sweeps checked against all 100 windows')
for name in ['fixed','pair']:
    f=logs/'mapping'/name
    m=(f/(name+'-map.log')).read_text()
    dff=int(re.search(r'^\s*(\d+)\s+\S+\s+DFF_X1\s*$',m,re.M)[1])
    check(dff==dict(pair=1407,fixed=1375)[name],name)
power=(logs/'power128.log').read_text()
check(power.count('VCD coverage=100.00%')==6 and 'WORKLOAD ENERGY PASS' in power,'power')
print('DFF counts and six VCD summaries checked')
