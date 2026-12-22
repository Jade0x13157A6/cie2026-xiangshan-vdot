"""One fixed winner chosen by the two-step pilot, then fresh AB AB AB and greedy verification."""
from series import series
from score import *
import shutil
def choose(pilot):
    assert (pilot/'status').read_text().strip()=='0'
    boots=trials(pilot)
    assert [measure(b)[1] for b in boots]==['zero','u16']
    assert len({measure(b)[0] for b in boots})==1
    d,m,_=measure(min(boots,key=total))
    assert min(map(total,boots))<175664
    return d,m
def runqueue(root,pilot,kind):
    d,m=choose(pilot)
    print(now(),d,m,kind,flush=True)
    (root/'selection').write_text(f'{d}\n{m}\n')
    if kind=='repeat':
        series(root,d,['rv2',m]*3)
    elif kind=='generate':
        os.environ['R4_DEPLOY']='1'
        from images import build
        meta=json.loads((d/'manifest.json').read_text())
        for n in (6,16):
            while True:
                h=health()
                if h['status']!='Discharging' and h['ac']==1 and h['mem']>2600 and h['temp']<86:break
                time.sleep(4)
            dest=build(root,n,meta['options'],True)
            elf=Path(json.loads((dest/'manifest.json').read_text())['elf'])
            shutil.copy2(elf,dest/elf.name)
            p=root/f'steps{n}'
            p.mkdir()
            # Same RAM image for dedicated NEMU and the core. Include matched RVV software audit.
            from series import audit
            audit(p,dest,'rv2')
            series(p,dest,[m])
    else:raise ValueError(kind)
if __name__=='__main__':runqueue(Path(sys.argv[-1]),Path(sys.argv[1]),sys.argv[2])
