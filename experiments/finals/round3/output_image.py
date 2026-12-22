"""Install a leaf routine in the reserved slot of a *new copy* of the frozen image."""
from pathlib import Path
import tempfile,hashlib,subprocess,re,sys
from writeback import modes
ws=Path('../../..').resolve()
build=Path(next(l for l in Path(sys.argv[1]).read_text().splitlines() if l.startswith(str(ws/'core-pilot.'))))
tag=sys.argv[2]
assert tag in modes[1:]
out=Path(tempfile.mkdtemp(dir=ws,prefix='r3output.'))
print(out,flush=True)
frozen=Path(Path('round3/logs/images.log').read_text().splitlines()[0])/'pipe16.bin'
elf=build/'build/pilot-riscv64-xs.elf'
def nm(elf):
    return {p[3]:(int(p[0],16)-0x80000000,int(p[1],16)) for l in subprocess.check_output(['riscv64-unknown-elf-nm','-S',str(elf)],text=True).splitlines() if len(p:=l.split())==4}
base=Path(next(l for l in Path('round3/logs/fair-build.log').read_text().splitlines() if l.startswith(str(ws/'core-pilot.'))))
off,size=nm(base/'build/pilot-riscv64-xs.elf')['pipe16']
start,n=nm(elf)['pipe16']
assert start==off and n<=size and (size-n)%2==0
code=elf.with_suffix('.bin').read_bytes()[start:start+n]
asm=subprocess.check_output(['riscv64-unknown-elf-objdump','-d','--disassemble=pipe16',str(elf)],text=True)
print(asm)
assert all(x not in asm for x in ('auipc','jal','call','gp,'))
assert code.endswith(bytes.fromhex('8280')) and sum(int(x,16)&0xfe00707f==0xce000057 for x in re.findall(r'^\s*[0-9a-f]+:\s+([0-9a-f]{8})',asm,re.M))==16
raw=frozen.read_bytes()
image=bytearray(raw)
image[off:off+size]=code+bytes.fromhex('0100')*((size-n)//2)
assert len(image)==len(raw) and image[:off]==raw[:off] and image[off+size:]==raw[off+size:]
(out/(tag+'.bin')).write_bytes(image)
print('offset',off,'size',n,hashlib.sha256(image).hexdigest())
