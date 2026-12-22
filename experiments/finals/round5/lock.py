"""Record immutable input IDs from the public gitlinks, not from local refs."""
from clean import *
import sys
src=Path(sys.argv[1]).resolve()
pins=json.loads((patch/'upstream/pins.json').read_text())
gitlinks={}
for name,children in [('xs-env',['DRAMsim3']),('xiangshan',['difftest','huancun','fudian','utility','coupledL2','openLLC','src/main/resources/aia']),('rocket-chip',['hardfloat','cde']),('XiangShan/openLLC',['openNCB']),('DRAMsim3',['ext/SuperLU_MT_3.1'])]:
    root=Path(roots.get(name,name))
    for child in children:
        typ=git(src/root,'ls-tree',pins.get(name) or gitlinks[name],child).split()
        assert typ[1]=='commit'
        path=root/child
        git(src/path,'cat-file','-e',typ[2]+'^{commit}')
        gitlinks[str(path)]=typ[2]
lock=dict(public=pins,local_base=local_pins,hardware=gitlinks,reference=deps)
for name in ['flake.nix','flake.lock']:
    raw=sp.check_output(['git','-C',src,'show',pins['xs-env']+':'+name])
    lock[name]=hashlib.sha256(raw).hexdigest()
    (pkg/'reference'/name).write_bytes(raw)
(pkg/'dependencies.json').write_text(json.dumps(lock,indent=2)+'\n')
