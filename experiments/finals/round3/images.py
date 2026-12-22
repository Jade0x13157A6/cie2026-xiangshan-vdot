"""Generate once-linked, address-identical AM binaries by permuting only weights."""
import hashlib,subprocess,re,sys,tempfile
from pathlib import Path
from fair import modes,kernel,pack
ws=Path('../../..').resolve()
build=Path(next(l for l in Path(sys.argv[1]).read_text().splitlines() if l.startswith(str(ws/'core-pilot.'))))
out=Path(tempfile.mkdtemp(prefix='r3images.',dir=ws))
print(out,flush=True)
elf=build/'build/pilot-riscv64-xs.elf'
raw=elf.with_suffix('.bin').read_bytes()
sym={}
for line in subprocess.check_output(['riscv64-unknown-elf-nm','-S',str(elf)],text=True).splitlines():
    p=line.split()
    if len(p)==4:sym[p[-1]]=int(p[0],16)-0x80000000,int(p[1],16)
sha=lambda data:hashlib.sha256(data).hexdigest()
idx,size=sym['selector']
assert size==4 and int.from_bytes(raw[idx:idx+4],'little')==0x5ab20000
dims=[64,64,64,64,64,176,64]*5+[64]
mask=bytearray(len(raw))
mask[idx:idx+4]=b'\1'*4
for m in modes:
    image=bytearray(raw)
    image[idx]=modes.index(m)
    for i,k in enumerate(dims):
        off,n=sym['d'+str(i)]
        assert 0<off<off+n<=len(image) and n%(k*16)==0
        mask[off:off+n]=b'\1'*n
        image[off:off+n]=pack(raw[off:off+n],n//k,k,kernel.variants[m][0],m=='rv16')
    if m=='old':assert raw==image
    constant=bytes(v for i,v in enumerate(image) if not mask[i])
    if m=='old':match=sha(constant);print('non-layout sha256',match,'permutable bytes',sum(mask))
    assert sha(constant)==match
    (out/(m+'.bin')).write_bytes(image)
    print(m,len(image),sha(image))
