"""One AM link. Change only a four-byte selector and the physical layout of d0..d35."""
from runner import *
if os.getenv('R4_DEPLOY'):
    from deploy import modes,layout,K
    source='round4/deploy.py'
elif os.getenv('R4_WHOLE'):
    from whole import modes,layout,K
    source='round4/whole.py'
else:
    from model import modes,layout,K
    source='round4/model.py'
import struct
def build(root,steps,options,check=False):
    root.mkdir(exist_ok=True)
    tag='kv' if check else 'perf'
    out=root/(tag+str(steps))
    out.mkdir()
    cmd=['bash','core.sh',source,'old',str(steps),options]
    if check:cmd.append('kv')
    with (out/'build.log').open('xb') as f:
        print(now(),out,'BUILD_ONLY=1',shlex.join(cmd),flush=True)
        sp.run(cmd,env=dict(os.environ,BUILD_ONLY='1',PYTHONDONTWRITEBYTECODE='1'),stdout=f,stderr=sp.STDOUT,check=True)
    path=next(l for l in (out/'build.log').read_text().splitlines() if l.startswith(str(ws/'core-pilot.')))
    elf=Path(path)/'build/pilot-riscv64-xs.elf'
    sym={p[3]:(int(p[0],16)-0x80000000,int(p[1],16)) for l in sp.check_output(['riscv64-unknown-elf-nm','-S',str(elf)],text=True).splitlines() if len(p:=l.split())==4}
    raw=elf.with_suffix('.bin').read_bytes()
    idx,size=sym['selector']
    assert size==4 and int.from_bytes(raw[idx:idx+4],'little')==0x5ab20000
    dims=[64,64,64,64,64,176,64]*5+[64]
    mask=bytearray(len(raw));mask[idx:idx+4]=b'\1'*4
    data={}
    for mode in modes:
        b=layout(mode)
        image=bytearray(raw)
        image[idx]=modes.index(mode)
        for i,k in enumerate(dims):
            off,n=sym['d'+str(i)]
            assert 0<off<off+n<=len(image) and n%(k*16)==0
            if 'align' in options:assert off%128==0
            mask[off:off+n]=b'\1'*n
            image[off:off+n]=K.gemv.pack(raw[off:off+n],n//k,k,K.variants[b][0],b=='rv16')
        if mode=='old':assert raw==image
        h=hashlib.sha256(bytes(v for i,v in enumerate(image) if not mask[i])).hexdigest()
        if mode=='old':match=h
        assert h==match and sum(mask)==263172
        path=out/(mode+'.bin')
        path.write_bytes(image)
        data[mode]=sha(path)
    (out/'manifest.json').write_text(json.dumps(dict(elf=str(elf),elf_sha=sha(elf),cmd=cmd,options=options,steps=steps,check_kv=check,constant=match,binaries=data),indent=2))
    print(out,'identical outside 263172 bytes',match,flush=True)
    return out
if __name__=='__main__':build(Path(sys.argv[-1]),int(sys.argv[1]),sys.argv[2],'kv' in sys.argv[3:])
