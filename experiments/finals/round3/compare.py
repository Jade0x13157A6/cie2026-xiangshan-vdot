"""Extract and compare the cached top with the unmodified, independently emitted modules."""
from pathlib import Path
import re,hashlib,difflib
d=Path(Path('round3/logs/overlay.log').read_text().splitlines()[0])
parent=Path('../../../xs-env/XiangShan/build/rtl/SimTop.fir')
def read(src):
    out=None
    with open(src,'rb') as f:
        for l in f:
            if l.startswith((b'  module ',b'  extmodule ',b'  public module ',b'  intmodule ')):
                if out:yield name,out
                match=re.match(rb'  (?:public )?module (VIAluFix|DecodeUnit|CSR)(?:_\d+)? :',l)
                out=None
                if match:name=l.split(b' :')[0].split()[-1].decode();out=[]
            if out is not None:out.append(l.decode())
    if out:yield name,out
def norm(lines):
    return [s.split(' @[')[0].rstrip()+'\n' for s in lines if s.strip()]
if __name__=='__main__':
    for name,lines in read(parent):
        print(name,len(lines),flush=True)
        (d/(name+'.parent')).write_text(''.join(lines))
    for group,top in [('alu','VIAluFix'),('csr','CSR'),('dec','DecodeUnit')]:
        for phase in ('pre','post'):
            standalone=norm(dict(read(d/(phase+group+'.fir')))[top])
            orig=norm((d/(top+'.parent')).read_text().splitlines(True))
            delta=list(difflib.unified_diff(orig,standalone,n=1))
            (d/(phase+group+'.diff')).write_text(''.join(delta))
            print(phase,group,len(orig),len(standalone),len(delta))
