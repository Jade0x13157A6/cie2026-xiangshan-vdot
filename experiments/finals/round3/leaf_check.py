"""Verify the paired images outside two predeclared function slots, including padding."""
from pathlib import Path
import subprocess as sp,sys
def elf(path):
    d=next(l for l in Path(path).read_text().splitlines() if l.startswith(str(Path('../../..').resolve()/'core-pilot.')))
    return Path(d)/'build/pilot-riscv64-xs.elf'
def nm(f):
    return {p[3]:(int(p[0],16)-0x80000000,int(p[1],16)) for l in sp.check_output(['riscv64-unknown-elf-nm','-S',str(f)],text=True).splitlines() if len(p:=l.split())==4}
a,b=map(elf,['round3/logs/fair-build.log',sys.argv[1]])
old,new=nm(a),nm(b)
orig,modified=[f.with_suffix('.bin').read_bytes() for f in [a,b]]
rest=bytearray(modified)
for m in ('rv16','u16'):
    off,n=old[m]
    assert new[m]==old[m]
    print(m,hex(off),n)
    assert modified[off+n-26:off+n]==bytes.fromhex('8280'+'0100'*12)
    rest[off:off+n]=orig[off:off+n]
assert rest==orig
print('MATCH outside two function ranges',len(rest),flush=True)
