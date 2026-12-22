"""Count architectural instructions between matching mcycle PCs on an identical AM binary.
The isolated .so is used read-only. No trap patch, counter substitution or PC override.
"""
from pathlib import Path
import tempfile
import ctypes as C,sys,re,subprocess,hashlib,collections
import os,json,struct
images=Path(sys.argv[1]).resolve()
mode=sys.argv[2]
meta={'elf':'transition.elf'} if mode=='transition' else json.loads((images/'manifest.json').read_text())
ref=Path(os.environ['NEMU_HOME']).resolve()
elf=images/meta['elf']
image=(images/(mode+'.bin')).read_bytes()
ws=Path.cwd()
tool=os.getenv('CROSS_TOOLS','riscv64-unknown-elf-')
dis=subprocess.check_output([tool+'objdump','-d',str(elf)],text=True)
ops={int(a,16):int(w,16) for a,w in re.findall(r'^\s*([0-9a-f]+):\s+([0-9a-f]{4,8})\s+',dis,re.M)}
if mode!="transition":begin,end=[addr for addr,w in ops.items() if w&0xfffff07f==0xb0002073]
symbols={n:int(x,16) for x,n in re.findall(r'^([0-9a-f]+) <([^>]+)>:',dis,re.M)}
entry={a:k for k,a in symbols.items() if k.split('.')[0] in ('qk8','soft','value8','argmax','swiglu','rms','rope',mode)}
print(mode,hashlib.sha256(image).hexdigest(),flush=True)
lib=C.CDLL(str(ref/'build/riscv64-nemu-interpreter-so'))
lib.difftest_set_ramsize(C.c_size_t(32<<20))
lib.difftest_init()
# Standalone NEMU has no XiangShan AM UARTLite at 0x4060000c.
# Boot from a separate guest flash that calls C main, not AM _trm_init.
# The RAM image, including the complete timing window, is byte-identical.
tmp=Path(tempfile.mkdtemp(dir=ws,prefix='flash.'))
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
subprocess.run([tool+'gcc','-march=rv64gcv','-nostdlib','-Wl,-Ttext=0x10000000','entry.S','-o','entry.elf'],check=True,cwd=tmp)
subprocess.run([tool+'objcopy','-O','binary','entry.elf','entry.bin'],check=True,cwd=tmp)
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
if mode=='transition':
    counts=collections.Counter()
    for i in range(25000):
        pc=state[82]
        if pc==symbols['printf_']:
            print('PASS directed guest reached success after checking all words and vstart',i,counts)
            assert len(counts)==5
            sys.exit(0)
        if pc==0:raise RuntimeError(('trap',hex(last)))
        last=pc
        code=ops.get(pc,0)&0xfe00707f
        if code in [0xca000057,0xce000057,0xe6000057,0xea000057,0xee000057]:counts[hex(code)]+=1
        step(1)
    raise RuntimeError(('no success printf',hex(pc),counts,hex(state[10])))
assert hashlib.sha256(image).hexdigest()==meta['binaries'][mode]
assert hashlib.sha256(elf.read_bytes()).hexdigest()==meta['elf_sha']
sym={p[-1]:int(p[0],16) for l in subprocess.check_output([tool+'nm',str(elf)],text=True).splitlines() if len(p:=l.split())==3}
def read(a,n):
    buf=C.create_string_buffer(n)
    lib.difftest_memcpy(a,buf,n,False)
    return buf.raw
oracle=Path(__file__).resolve().parent/'reference'
logits=(oracle/'logits').read_bytes()
kv=(oracle/'kv').read_bytes()
tokens=list(map(int,(oracle/'tokens').read_text().split()))
entrypoints={a:k.split('.')[0] for k,a in symbols.items()}
pos=0
active=False
funcs={}
for l in subprocess.check_output([tool+'nm','-S',str(elf)],text=True).splitlines():
    p=l.split()
    if len(p)==4 and p[2] in ('T','t'):
        a,n=int(p[0],16),int(p[1],16)
        for pc in range(a,a+n,2):funcs[pc]=p[-1].split('.')[0]
for it in range(400000*meta['steps']):
    pc=state[82]
    if pc==sym['printf_']:
        assert pos==meta['steps'] and not active
        print('PASS all logits, KV, greedy sequence',tokens[:pos])
        break
    if pc==begin:
        assert not active
        active=True
        count=collections.Counter()
    if pc==end:
        assert active
        active=False
        assert read(sym['logits'],2048)==logits[2048*pos:2048*(pos+1)],pos
        for l in range(5):
            for t in range(pos+1):
                k=read(sym['keys']+4*(l*512*32+t//8*256),1024)
                v=read(sym['vals']+4*(l*512+t)*32,128)
                a=((t*5+l)*192+128)*4
                assert b''.join(k[i:i+4] for i in range(4*(t%8),1024,32))+v==kv[a:a+256],(pos,l,t)
        assert count['dot']==(0 if mode.startswith('rv') else 263168//(8 if mode in ('old','swg') else 16))
        if 'heads8' in meta['options']:
            assert count['across']==(5 if 1<=pos<8 else 0)
            assert count['pair']==(20 if pos>=8 else 0)
        print('position',pos,json.dumps(count,sort_keys=True),flush=True)
        pos+=1
    if active:
        count['steps']+=1
        if entrypoints.get(pc)=='pair_heads':count['pair']+=1
        if entrypoints.get(pc)=='across':count['across']+=1
        if funcs[pc] in ('fu64','old','swg','u16','rv16','fu16','adapt','rvf','fu4','keep','zero','loop','rv1','rv2','rvloop'):
            count['gemv']+=1
            w=ops[pc]
            if w&0xfe00707f in (0xca000057,0xce000057):count['dot']+=1
            if w&0x707f==0x7057:count['vset']+=1
            if w&127==7 and (w>>12)&7 in (0,5,6,7):count['vload']+=1
            if w&127==39 and (w>>12)&7 in (0,5,6,7):count['vstore']+=1
    step(1)
else:raise RuntimeError(('missing printf',hex(pc)))
