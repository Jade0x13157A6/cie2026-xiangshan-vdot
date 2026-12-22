"""Count architectural instructions between matching mcycle PCs on an identical AM binary.
The isolated .so is used read-only. No trap patch, counter substitution or PC override.
"""
from pathlib import Path
import tempfile
import ctypes as C,sys,re,subprocess,hashlib,collections
mode=sys.argv[1]
ws=Path('../../..').resolve()
build=Path(next(l for l in Path('round3/logs/fair-build.log').read_text().splitlines() if l.startswith(str(ws/'core-pilot.'))))
import os
images=Path(Path(os.getenv('IMAGES','round3/logs/images.log')).read_text().splitlines()[0])
ref=Path(Path('round3/logs/ref2.log').read_text().splitlines()[0])
if mode=='swg':images=Path(Path('round3/logs/swg-image.log').read_text().splitlines()[0])
image=(images/(mode+'.bin')).read_bytes() if (images/(mode+'.bin')).exists() else None
if mode=='swg':mode='sw'
elif mode not in ('old','sw','rv16','p16','g16','u16','pack16','pipe16','g8'):
    import os
    image=(Path(Path(os.environ['IMAGES']).read_text().splitlines()[0])/(mode+'.bin')).read_bytes()
    mode='pipe16'
elf=build/'build/pilot-riscv64-xs.elf'
dis=subprocess.check_output(['riscv64-unknown-elf-objdump','-d',str(elf)],text=True)
ops={int(a,16):int(w,16) for a,w in re.findall(r'^\s*([0-9a-f]+):\s+([0-9a-f]{4,8})\s+',dis,re.M)}
begin,end=[addr for addr,w in ops.items() if w&0xfffff07f==0xb0002073]
symbols={n:int(x,16) for x,n in re.findall(r'^([0-9a-f]+) <([^>]+)>:',dis,re.M)}
entry={a:k for k,a in symbols.items() if k.split('.')[0] in ('qk8','soft','value8','argmax','swiglu','rms','rope',mode)}
print(mode,hashlib.sha256(image).hexdigest(),hex(begin),hex(end),flush=True)
lib=C.CDLL(str(ref/'build/riscv64-nemu-interpreter-so'))
lib.difftest_set_ramsize(C.c_size_t(32<<20))
lib.difftest_init()
# Standalone NEMU has no XiangShan AM UARTLite at 0x4060000c.
# Boot from a separate guest flash that calls C main, not AM _trm_init.
# The RAM image, including the complete timing window, is byte-identical.
tmp=Path(tempfile.mkdtemp(dir=ws,prefix='r3flash.'))
(tmp/'entry.S').write_text(f"""
.globl _start
_start:
  li sp,0x80117000
  li t0,0x6600
  csrs mstatus,t0
  li t0,{symbols['main']}
  jalr ra,t0,0
1: j 1b
""")
subprocess.run(['riscv64-unknown-elf-gcc','-march=rv64gcv','-nostdlib','-Wl,-Ttext=0x10000000','entry.S','-o','entry.elf'],check=True,cwd=tmp)
subprocess.run(['riscv64-unknown-elf-objcopy','-O','binary','entry.elf','entry.bin'],check=True,cwd=tmp)
lib.difftest_load_flash(str(tmp/'entry.bin').encode(),0)
lib.difftest_memcpy.argtypes=[C.c_uint64,C.c_void_p,C.c_size_t,C.c_bool]
lib.difftest_memcpy(0x80000000,image,len(image),True)
# RV64 gprs, fprs and 18 scalar CSR slots precede PC in this pinned NEMU.
assert 'CONFIG_FPU_NONE=y' not in (ref/'.config').read_text()
state=(C.c_uint64*83).in_dll(lib,'cpu')
assert state[82]==0x10000000,hex(state[82])
step=lib.difftest_exec
step.argtypes=[C.c_uint64]
step.restype=None
start=None
pos=0
for i in range(1000000):
    pc=state[82]
    if pc==begin:
        assert start is None
        start=i
        count=collections.Counter()
    if pc==end:
        assert start is not None
        print('pos',pos,'AM_steps',i-start,dict(count),flush=True)
        assert count[mode]==(5*(64+32+32+64+176+64+176)+512)//(8 if mode in ('old','sw','g8') else 16)
        assert count['dot']==(0 if mode=='rv16' else 263168//(8 if mode in ('old','sw') else 16))
        start=None
        pos+=1
        if pos==2:break
    if start is not None:
        if pc in entry:count[entry[pc]]+=1
        off=pc-0x80000000
        assert 0<=off<len(image)-3
        w=int.from_bytes(image[off:off+4],'little')
        if w&3!=3:w&=65535
        op=w&127
        if w&0xfe00707f in (0xca000057,0xce000057):count['dot']+=1
        if w&0x707f==0x7057:count['vset']+=1
        if op==7 and (w>>12)&7 in (0,5,6,7):count['vload']+=1
        if op==39 and (w>>12)&7 in (0,5,6,7):count['vstore']+=1
    step(1)
else:raise RuntimeError(('window missing',hex(state[82])))
