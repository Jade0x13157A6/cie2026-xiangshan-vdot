"""Regenerate the two-layout guest without changing calibration or the frozen selection."""
from pathlib import Path
from inputs import host,run as archive
import json,sys,tempfile,hashlib,subprocess
import numpy as np
from integrate import integrate
src=(host()/'0.c').read_text()
freeze=Path(sys.argv[1])
cfg=json.loads((freeze/'choice.json').read_text())
blob=(freeze/'model.bin').read_bytes()
assert cfg['sha']==hashlib.sha256(blob).hexdigest()
n=cfg['n']
block=blob[-64:]
assert sorted(block)==list(range(64)) and list(block[:n])==cfg['order'][:n]
scales=np.frombuffer(blob[-2112:-64],dtype='<f4')
data=blob[-2112-32768+192*n:-2112]
trans=bytearray()
off=0
for b in range(64):
    a=np.zeros((8,64),np.uint8)
    for k in range(0,64,8):
        if b<n:
            for i in range(0,8,2):
                rec=data[off:off+10]
                for j in (0,1):
                    mask=rec[8+j]
                    assert (mask&15).bit_count()==2 and (mask>>4).bit_count()==2
                    idx=[k+r for r in range(8) if mask>>r&1]
                    a[i+j,idx]=list(rec[4*j:4*j+4])
                off+=10
        else:
            a[:,k:k+8]=np.frombuffer(data[off:off+64],np.uint8).reshape(8,8)
            off+=64
    trans.extend(a.T.tobytes())
assert off==len(data)
def swap(name,vals):
    global src
    i=src.index('={',src.index(' '+name+'[]'))+2
    src=src[:i]+','.join(map(str,vals))+src[src.index('};',i):]
swap('d35',data)
swap('t35',trans)
swap('s35',[float(x).hex()+'f' for x in scales])
src=src.replace('d35,t35,s35,0','d35,t35,s35,'+str(n))
src=src.replace('static void mv_core(', 'static const uint8_t order[64]={'+','.join(map(str,block))+'};\nstatic void mv_core(')
src=src.replace('   int sp=mode','   int row=(m==mats+35?order[b]:b)*8;\n   int sp=mode').replace('iz[b*8+r]','iz[row+r]').replace('iz+b*8','iz+row')
count=int(sys.argv[2])
assert 0<count<=128
src=src.replace('#define COUNT 128','#define COUNT '+str(count))
d=Path(tempfile.mkdtemp(prefix='r2deploy.',dir=Path('../../..').resolve()))
print(d,flush=True)
(d/'host.c').write_text(src)
(d/'cls.c').write_text(integrate(src,count,'all'))
subprocess.run(['gcc','-O2','-DHOST_TEST','-DORIGINAL','-fno-fast-math','-ffp-contract=off','host.c','-lm','-o','host'],cwd=d,check=True)
z=subprocess.check_output(['./host'],cwd=d)
assert len(z)==count*2048
(d/'cls-greedy-opt.bin').write_bytes(z)
(d/'path').write_text(str(d))
print('Host greedy',np.frombuffer(z,dtype='<f4').reshape(-1,512).argmax(1).tolist(),flush=True)
subprocess.run([sys.executable,'-B','nemu.py',str(d/'path'),'cls'],check=True)
