"""One-time independent check against known hardware build roots and tested AM source."""
from clean import *
import sys
ws=Path(sys.argv[1])
for v in ('pair','fixed'):
    m=json.loads((Path(sys.argv[2])/v/'patched.json').read_text())
    for path,h in m.items():
        name,p=path.split('/',1)
        if name=='XiangShan':orig=ws/('r3core.nf7hgw5e' if v=='pair' else 'r2core.h79b0l4i')/p
        elif v=='pair' and name=='NEMU':orig=ws/'r3ref.al1h9bqm'/p
        else:orig=ws/'xs-env'/path
        print(v,path,orig.exists() and sha(orig)==h)
