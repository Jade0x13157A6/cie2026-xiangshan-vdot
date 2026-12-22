"""Audit the exact RAM image. Stop before UART, after every in-guest comparison."""
from pathlib import Path
import sys,json,struct
ws=Path('../../..').resolve()
images=Path(sys.argv[1])
meta=json.loads((images/'manifest.json').read_text())
mode=sys.argv[2]
image=(images/(mode+'.bin')).read_bytes()
elf=Path(meta['elf'])
src=Path('round3/replay.py').read_text()
exec(src[:src.index('mode=sys.argv')]+src[src.index("ref=Path("):src.index("if mode=='swg':images")]+src[src.index('dis=subprocess'):src.index('start=None')])
assert hashlib.sha256(image).hexdigest()==meta['binaries'][mode]
assert hashlib.sha256(elf.read_bytes()).hexdigest()==meta['elf_sha']
sym={p[-1]:int(p[0],16) for l in subprocess.check_output(['riscv64-unknown-elf-nm',str(elf)],text=True).splitlines() if len(p:=l.split())==3}
def read(a,n):
    buf=C.create_string_buffer(n)
    lib.difftest_memcpy(a,buf,n,False)
    return buf.raw
oracle=Path(Path('round4/logs/oracle.log').read_text().splitlines()[0])
logits=(oracle/'logits').read_bytes()
kv=(oracle/'kv').read_bytes()
tokens=list(map(int,(oracle/'tokens').read_text().split()))
entrypoints={a:k.split('.')[0] for k,a in symbols.items()}
pos=0
active=False
funcs={}
for l in subprocess.check_output(['riscv64-unknown-elf-nm','-S',str(elf)],text=True).splitlines():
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
        if funcs[pc] in ('fu64',*meta['binaries']):
            count['gemv']+=1
            w=ops[pc]
            if w&0xfe00707f in (0xca000057,0xce000057):count['dot']+=1
            if w&0x707f==0x7057:count['vset']+=1
            if w&127==7 and (w>>12)&7 in (0,5,6,7):count['vload']+=1
            if w&127==39 and (w>>12)&7 in (0,5,6,7):count['vstore']+=1
    step(1)
else:raise RuntimeError(('missing printf',hex(pc)))
