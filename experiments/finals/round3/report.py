"""Aggregate only validated complete windows. Optional raw capture in a fresh directory."""
from pathlib import Path
import sys,re,hashlib,shutil,csv,os
root=Path('round3/logs')
screen=Path(os.environ.get('SCREEN',root/'screen.scMMJ605'))
controls=Path(os.environ.get('CONTROLS',root/'controls.BVvbnQXA'))
extra=Path(os.getenv('EXTRA',root/'extra.sVheGLD8'))
refine=Path(os.getenv('REFINE',root/'refine.jDe7KYrU'))
modes=['old','sw','rv16','p16','g16','u16','pack16','pipe16','g8']
trials=[('legacy','old',root/'legacy.log'),('fixed','old',controls/'old.log'),('fixed','sw',controls/'sw.log'),('fixed','swg',extra/'swg.log'),('fixed','rv16',controls/'rv16.log'),('pair','pipe16',screen/'pipe16.log'),('pair','u16',extra/'u16.log'),('pair','rv16',screen/'rv16.log')]
new=(refine/'scores').read_text().splitlines()[-1]
if new!='pipe16':trials.append(('pair',new,refine/(new+'.log')))
leaf=Path(os.environ.get('LEAF',root/'leaf.qzXUeokJ'))
trials.extend(('leaf',m,leaf/(m+'.log')) for m in ['rv16','u16'])
target=Path(sys.argv[1]) if len(sys.argv)>1 else None
if target:target.mkdir(exist_ok=False)
def raw(path):
    if not path.exists():return
    s=path.read_text()
    if 'HIT GOOD TRAP' not in s:return
    file=Path(s.splitlines()[0])/'run'
    if not file.exists():
        file=root/'raw'/(path.parent.name+'-'+path.name)
    text=file.read_text()
    assert 'HIT GOOD TRAP' in text and 'Difftest enabled' in text and 'Seed=0 ' in text
    if target:shutil.copyfile(file,target/(path.parent.name+'-'+path.name))
    return text
if target:
    for folder in (controls,screen):
        for log in folder.glob('*.log'):
            if log.stem not in modes and log.stem!='pick':raw(log)
    for i in [4,6]:raw(refine/f'mat{i}.log')
    shutil.copytree(Path((root/'build.tmmuu2B7/check.log').read_text().splitlines()[0]),target/'compat',ignore=shutil.ignore_patterns('*.build'))
refs={}
for log in (root/'pc.log',root/'swg-pc.log',refine/'pc.log',root/'leaf-pc.log'):
    if not log.exists():continue
    for line in log.read_text().splitlines():
        p=line.split()
        if '0x80000ee0' in line:
            key=p[1]
            refs[key]=[]
        elif line.startswith('pos '):
            refs[key].append(int(p[3]))
            if p[1]=='1':assert all(f"'{fn}': 40" in line for fn in ('qk8','soft','value8.constprop.0'))
table={}
for cpu,m,path in trials:
    text=raw(path)
    if not text:continue
    img=Path(re.search(r'The image is (.*)',text)[1])
    assert img.name==m+'.bin'
    h=next(l.split()[0] for l in path.read_text().splitlines() if l.endswith('  '+str(img)))
    if img.exists():assert hashlib.sha256(img.read_bytes()).hexdigest()==h
    assert len(refs[h])==2
    assert h in path.read_text()
    rows=[tuple(map(int,t)) for t in re.findall(r'mode=(\d+) pos=(\d+) token=(\d+) cycles=(\d+) ins=(\d+)',text)]
    assert [r[:3] for r in rows]==[(modes.index('sw' if m=='swg' else 'pipe16' if m==new else m),i,t) for i,t in enumerate((403,407))]
    values=[tuple(row[j] for row in rows) for j in (3,4)]
    table[cpu,m]=(*values[0],sum(values[0]),*values[1],sum(values[1]),sum(refs[h]))
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('core kernel cycle0 cycle1 cycles instret0 instret1 instret NEMU_PC_steps matched_RVV_cycles matched_ratio'.split())
for (cpu,m),v in table.items():
    c='fixed' if cpu=='legacy' else cpu
    ref=table.get((c,'rv16'))
    w.writerow([cpu,m,*v,ref[2] if ref else '',round(ref[2]/v[2],6) if ref else ''])
