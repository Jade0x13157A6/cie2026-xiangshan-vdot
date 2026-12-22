"""Isolate vector dequantization with the exact preceding weights and fast kernels."""
from pathlib import Path
import tempfile,subprocess,sys
from forward import source
def dequant(variant,count,feedback):
    src,ref=source(variant,count,feedback)
    body=' for(int j=0;j<m->rows;++j)out[j]=((float)iz[j]*m->s[j])*s;'
    assert src.count(body)==1
    src=src.replace('static float qscale;', '#include <riscv_vector.h>\n'+Path('round2/dequant.h').read_text()+'\nstatic float qscale;')
    return src.replace(body,' dequant(out,iz,m->s,s,m->rows);'),ref
if sys.argv[1]=='check':
    d=Path(tempfile.mkdtemp(prefix='r2epi.',dir=Path('../../..').resolve()))
    print(d,flush=True)
    (d/'path').write_text(str(d))
    for variant in ('dense','mixed'):
        src,ref=dequant(variant,2,False)
        (d/(variant+'.c')).write_text(src)
        (d/(variant+'-greedy-opt.bin')).write_bytes(ref)
        subprocess.run([sys.executable,'-B','nemu.py',str(d/'path'),variant],check=True)
else:
    assert sys.argv[1] in ('dense','mixed')
    print(dequant(sys.argv[1],int(sys.argv[2]),True)[0])
