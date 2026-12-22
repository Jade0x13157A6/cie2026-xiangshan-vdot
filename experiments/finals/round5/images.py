"""Repack the single ELF link, reject changed image bytes or timing code."""
import subprocess,json,hashlib,sys,os
from pathlib import Path
pkg=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def pack(w,r,k,b,rv):
    raw=bytearray(r*k)
    for i in range(r):
        for j in range(k):
            ix=i//b*b*k+(j*b+i%b if rv else j//8*8*b+i%b*8+j%8)
            raw[ix]=w[i//8*8*k+j//8*64+i%8*8+j%8]
    return raw
def build(case,out):
    meta=json.loads((pkg/'artifacts'/case/'manifest.json').read_text())
    elf=out/'build/pilot-riscv64-xs.elf'
    assert sha((out/'main.c').read_bytes())==meta['source_sha']
    tool=os.getenv('CROSS_TOOLS','riscv64-unknown-elf-')
    sym={p[3]:(int(p[0],16)-0x80000000,int(p[1],16)) for l in subprocess.check_output([tool+'nm','-S',elf],text=True).splitlines() if len(p:=l.split())==4}
    raw=elf.with_suffix('.bin').read_bytes()
    idx,size=sym['selector']
    assert size==4 and int.from_bytes(raw[idx:idx+4],'little')==0x5ab20000
    mask=bytearray(len(raw));mask[idx:idx+4]=b'\1'*4
    for mode,h in meta['binaries'].items():
        image=bytearray(raw)
        image[idx]=dict(old=0,swg=1,u16=2,zero=9,rv2=12)[mode]
        for i,k in enumerate([64,64,64,64,64,176,64]*5+[64]):
            off,n=sym['d'+str(i)]
            assert off%128==0 and 0<off<off+n<=len(raw) and n%(k*16)==0
            mask[off:off+n]=b'\1'*n
            if mode not in ('old','swg'):image[off:off+n]=pack(raw[off:off+n],n//k,k,16,mode=='rv2')
        assert sum(mask)==263172 and sha(bytes(v for i,v in enumerate(image) if not mask[i]))==meta['constant']
        (out/(mode+'.bin')).write_bytes(image)
        assert sha(image)==h,(mode,sha(image),h)
        print('PASS',case,mode,h,flush=True)
    (out/'pilot.elf').write_bytes(elf.read_bytes())
    meta['elf_sha']=sha(elf.read_bytes())
    print('ELF SHA including paths and symbols',meta['elf_sha'])
    (out/'manifest.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':build(sys.argv[1],Path(sys.argv[2]))
