"""Extract measured segment medians. Keep host and guest units separate."""
import collections,statistics,json,re,sys
from pathlib import Path
logs=Path('logs')
times=collections.defaultdict(list)
for line in (logs/'profile2.log').read_text().splitlines()[1:]:
    if 'host_ns' in line:
        variant=line.split()[0]
        continue
    mode,end,name,ns=line.split()
    times[variant,mode,end,name].append(int(ns))
for (variant,mode,end,name),ns in times.items():
    assert len(ns)==3
    if mode=='1':
        n={'16':16,'64':48,'128':64}[end]
        print('Host ns/position',variant,end,name,round(statistics.median(ns)/n))
for tag in sys.argv[1:]:
    base=Path((logs/(tag+'.log')).read_text().splitlines()[0])
    for f in sorted(base.glob('*/*.mapped.json')):
        name=f.name.split('.')[0]
        sta=f.with_name(name+'-sta.log')
        if not sta.exists():continue
        txt=sta.read_text()
        assert 'Startpoint:' in txt and not re.search(r'(?i)(unresolved|black box|not found|unconstrained endpoint)',txt)
        slack=re.search(r'worst slack(?: max)?\s+([-\d.]+)',txt).group(1)
        area=re.findall(r'Chip area[^:]*:\s*([\d.]+)',f.with_name(name+'-map.log').read_text())[-1]
        cells=json.loads(f.read_text())['modules']['VIAluFix']['cells']
        cnt=collections.Counter(cell['type'] for cell in cells.values())
        print('PPA',name,len(cells),sum(v for k,v in cnt.items() if 'DFF' in k),area,slack,json.dumps(cnt,sort_keys=True))
