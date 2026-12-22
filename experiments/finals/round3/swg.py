"""Secondary software-only experiment. Compare against frozen sw while holding addresses fixed."""
from pathlib import Path
import fair,supply,sys,tempfile,re,hashlib,subprocess
if len(sys.argv)==1:
    src=fair.image('sw',2)
    assert src.count(fair.kernel.program('sw'))==1
    print(src.replace(fair.kernel.program('sw'),supply.extra('swg').replace('void swg(','void sw(')))
else:
    ws=Path('../../..').resolve()
    src=Path(next(l for l in Path(sys.argv[1]).read_text().splitlines() if l.startswith(str(ws/'core-pilot.'))))
    out=Path(tempfile.mkdtemp(dir=ws,prefix='r3swg.'))
    print(out,flush=True)
    old=Path(Path('round3/logs/images.log').read_text().splitlines()[0])/'sw.bin'
    elf=src/'build/pilot-riscv64-xs.elf'
    sym={p[3]:(int(p[0],16)-0x80000000,int(p[1],16)) for l in subprocess.check_output(['riscv64-unknown-elf-nm','-S',str(elf)],text=True).splitlines() if len(p:=l.split())==4}
    start,n=sym['sw']
    assert start==0x1f8 and n<=200 and n%2==0
    code=elf.with_suffix('.bin').read_bytes()[start:start+n]
    asm=subprocess.check_output(['riscv64-unknown-elf-objdump','-d','--disassemble=sw',str(elf)],text=True)
    print(asm)
    assert 'vl4r.v' in asm or 'vl4re8.v' in asm
    assert all(x not in asm for x in ('auipc','jal','call','gp,'))
    assert code.endswith(bytes.fromhex('8280'))
    # Function has no external references. Fill unreachable tail with C.NOPs only.
    image=bytearray(old.read_bytes())
    image[start:start+200]=code+bytes.fromhex('0100')*((200-n)//2)
    assert len(image)==len(old.read_bytes())
    (out/'swg.bin').write_bytes(image)
    print('offset',start,'size',n,hashlib.sha256(image).hexdigest())
