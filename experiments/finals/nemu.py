"""Standalone NEMU functional runner. No RTL, no timing. Compare all logits to Host."""
from pathlib import Path
import ctypes as C, subprocess as sp,sys,tempfile,hashlib
masks=sys.argv[1]=='masks'
out=Path(tempfile.mkdtemp(prefix='nemu.',dir=Path('../../..').resolve()))
print(out,flush=True)
rows=sys.argv[2]
trap=sys.argv[1]=='trap'
if trap:
    src=sp.check_output([sys.executable,'trap.py',rows],text=True)
elif masks:
    assert 1<=int(rows)<=65536
    src='#define LIMIT '+rows+'\n'+Path('masks.c').read_text()
else:
    d=Path(Path(sys.argv[1]).read_text().splitlines()[0])
    src=(d/(rows+'.c')).read_text()
assert masks or '#include <klib.h>' in src
src=src.replace('#include <klib.h>','#define printf(...) ((void)0)')
src=src.replace('int main(void){','int compute(void){')
src+=r'''
volatile unsigned long done;
void run(void){
  int rc=compute();
  done=rc?2:1;
  for(;;)asm volatile("nop");
}
asm(".section .text.unlikely,\"ax\"\n.global _start\n_start:\n"
    "li t0,0x6600\ncsrs mstatus,t0\nli sp,0x81000000\ncall run\n.previous\n");
'''
(out/'compute.c').write_text(src)
tool='riscv64-unknown-elf-'
sp.run([tool+'gcc','--version'],check=True)
sp.run([tool+'gcc','-O2','-ffreestanding','-fno-tree-loop-distribute-patterns','-fno-tree-vectorize','-ffp-contract=off','-fno-fast-math',
        '-march=rv64gcv_zba','-mabi=lp64d','-mcmodel=medany','-mno-relax','-nostdlib',
        '-Wl,-Ttext=0x80000000','compute.c','-o','model.elf'],check=True,cwd=out)
sp.run([tool+'objcopy','-O','binary','model.elf','model.bin'],check=True,cwd=out)
sym={l.split()[2]:int(l.split()[0],16) for l in sp.check_output([tool+'nm','model.elf'],text=True,cwd=out).splitlines() if len(l.split())==3}
assert sym['_start']==0x80000000
image=(out/'model.bin').read_bytes()
print('image',len(image),hashlib.sha256(image).hexdigest(),flush=True)
lib=C.CDLL(str(Path('../../../xs-env/NEMU/build/riscv64-nemu-interpreter-so').resolve()))
lib.difftest_set_ramsize(C.c_size_t(32<<20))
lib.difftest_init()
lib.difftest_load_flash(None,0)
(out/'step.c').write_text('''#include <stdint.h>
void step(void (*exec)(uint64_t)){
  for(int i=0;i<10000;i++)exec(1);
}''')
sp.run(['gcc','-O2','-shared','-fPIC','step.c','-o','step.so'],check=True,cwd=out)
step=C.CDLL(str(out/'step.so')).step
lib.difftest_memcpy.argtypes=[C.c_uint64,C.c_void_p,C.c_size_t,C.c_bool]
lib.difftest_memcpy(0x80000000,image,len(image),True)
def read(addr,n):
    buf=C.create_string_buffer(n)
    lib.difftest_memcpy(addr,buf,n,False)
    return buf.raw
assert read(0x80000000,16)==image[:16]
for i in range(20000):
    step(lib.difftest_exec)
    rc=int.from_bytes(read(sym['done'],8),'little')
    if rc:break
else:
    lib.difftest_display()
    raise RuntimeError('execution limit')
assert rc==1,rc
if trap:
    print('NEMU trap PASS',rows)
    sys.exit()
if masks:
    legal,illegal=[int.from_bytes(read(sym[k],4),'little') for k in ('legal','illegal')]
    print('NEMU masks',rows,'legal instructions',legal,'illegal instructions',illegal)
    assert legal+illegal==2*int(rows)
    if int(rows)==65536:assert legal==2592
    sys.exit()
ref=(d/(rows+'-greedy-opt.bin')).read_bytes()
got=read(sym['ref_logits'],len(ref))
assert got==ref, next(j for j,(a,b) in enumerate(zip(ref,got)) if a!=b)
print('NEMU PASS rows',rows,'tokens',len(ref)//2048,'both layouts; logits SHA256',hashlib.sha256(got).hexdigest())
