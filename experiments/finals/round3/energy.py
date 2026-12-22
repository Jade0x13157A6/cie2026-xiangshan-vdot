"""VIAluFix zero-delay energy for identical pairs of row updates, including compatibility mode."""
import sys,tempfile,hashlib,subprocess
from pathlib import Path
src=Path('../../scripts/final/stage4_workload_energy.py')
ws=Path('../../..').resolve()
d=Path(tempfile.mkdtemp(prefix='r3energy.',dir=ws))
print(d,flush=True)
base=d/'cie2026-jade-vdot/results/stage4/final-ppa-matched'
base.mkdir(parents=True)
(base/'gate-pilot').symlink_to(Path('../../results/stage4/final-ppa-matched/gate-pilot').resolve())
pair=Path(Path('round3/logs/ppa.log').read_text().splitlines()[0])/'pair'
for name,sub,orig in [('fixed',ws/'ppa.qc8DsO/fixed','fixed'),('compat',pair,'pair'),('pair',pair,'pair')]:
    for s in ['.sta.v','.sta.tcl','.mapped.json']:
        path=sub/(orig+s)
        (base/(name+s)).symlink_to(path)
        print(path,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
    assert str(sub/(orig+'.sta.v')) in (base/(name+'.sta.tcl')).read_text()
text=src.read_text().replace("('stage3','stage4')","('fixed','compat','pair')")
text=text[:text.index("    for kind in ('dense','sparse'):\n        e3=")]+text[text.index("    text='\\n'.join(lines)"):]
text=text.replace('raw.unlink(missing_ok=True)','assert not raw.exists()').replace('; raw.unlink()','')
a=text.index('def instructions(')
text=text[:a]+'''def instructions(version,kind,n,warm):
    if kind=='sparse':
        for a,w,old,d,ans in tasks(kind,n,warm):
            yield (122,0,8,a,w,old,ans,2)
        return
    rng=random.Random(20261222)
    acc=[0x7ffffff0,0x80000010]
    for i in range(n+warm):
        a=[rng.randrange(-128,128) for _ in range(8)]
        w=[rng.randrange(-128,128) for _ in range(16)]
        if i%16==4:a=[-128]*8;w=[-128]*8+[127]*8
        prev=acc.copy()
        acc=[(prev[j]+sum(x*y for x,y in zip(a,w[j*8:j*8+8])))&M32 for j in (0,1)]
        if version=='pair':
            yield (124,0,8,pack(a,8),pack(w,8),pack(prev,32),pack(acc,32),2)
        else:
            for j in (0,1):
                yield (123,0,8,pack(a,8),pack(w[8*j:8*j+8],8),prev[j],acc[j],1)
'''+text[text.index('def make_tb'):]
text=text.replace("factor=2 if version=='stage3' else 1","factor=2 if version!='pair' and kind=='dense' else 1")
text=text.replace('op in (122,123)','op in (122,123,124)').replace('mask=(1<<(32*lanes))-1','mask=M128')
(d/'power.py').write_text(text)
subprocess.run([sys.executable,'power.py','--root',str(d),'--cases',sys.argv[1]],cwd=d,check=True)
