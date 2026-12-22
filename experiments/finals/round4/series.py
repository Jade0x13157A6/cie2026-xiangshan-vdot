"""One host process per cold boot, no guest checkpoint or inline instrumentation."""
from runner import *
import re
def audit(root,d,m):
    audit_path=root/(m+'.audit')
    cmd=['python3','-B','round4/replay.py',str(d),m]
    print(now(),shlex.join(cmd),flush=True)
    with audit_path.open('xb') as f:sp.run(cmd,stdout=f,stderr=sp.STDOUT,check=True)
    assert 'PASS all logits' in audit_path.read_text()
def series(root,d,modes):
    meta=json.loads((d/'manifest.json').read_text())
    steps=meta['steps']
    tokens=list(map(int,(first(r/'logs/oracle.log')/'tokens').read_text().split()))[:steps]
    assert steps in [2,6,16]
    assert steps==2 or meta['check_kv']
    for m in dict.fromkeys(modes):audit(root,d,m)
    for i,m in enumerate(modes):
        img=d/(m+'.bin')
        assert sha(img)==meta['binaries'][m]
        label=f'{i+1:02d}-{m}'
        run(root,label,img,limit=900000 if steps==2 else 300000*steps)
        stats=re.findall(r'mode=(\d+) pos=(\d+) token=(\d+) cycles=(\d+) ins=(\d+)',(root/label/'run').read_text())
        assert len(stats)==steps and [int(t[1]) for t in stats]==list(range(steps))
        assert [int(t[2]) for t in stats]==tokens
        assert all(int(t[0])==list(meta['binaries']).index(m) for t in stats)
        print(now(),label,'cycles, minstret',*(sum(int(t[k]) for t in stats) for k in (3,4)),flush=True)
if __name__=='__main__':series(Path(sys.argv[-1]),Path(sys.argv[1]),sys.argv[2:-1])
