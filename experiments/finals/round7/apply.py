"""Append the R7 deltas to an R5 pair tree, checking only affected files."""
from pathlib import Path
import json,sys,hashlib,subprocess as sp
r=Path(__file__).resolve().parent
tree=Path(sys.argv[1]).resolve()
ref=json.loads((r.parent/'round5/public-pair.json').read_text())
hashes={}
commands=[]
for name,base in [('rocket-chip','XiangShan/rocket-chip'),('yunsuan','XiangShan/yunsuan'),('xs','XiangShan'),('NEMU','NEMU')]:
    p=r/'patches'/(name+'.patch')
    for line in p.read_text().splitlines():
        if line.startswith('--- a/'):
            k=base+'/'+line[6:]
            assert hashlib.sha256((tree/k).read_bytes()).hexdigest()==ref[k],k
            hashes[k]=None
    cmd=['git','apply','--no-index']
    sp.run(cmd+['--check',str(p)],cwd=tree/base,check=True)
    commands.append((tree/base,cmd+[str(p)]))
assert len(hashes)==8
for root,cmd in commands:sp.run(cmd,cwd=root,check=True)
for path in hashes:hashes[path]=hashlib.sha256((tree/path).read_bytes()).hexdigest()
expect=json.loads((r/'data/candidate.json').read_text())
assert hashes==expect
print('PASS R5 pair -> R7 delta, 8 source files',flush=True)
