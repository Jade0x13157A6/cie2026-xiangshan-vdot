"""Generate one AM-compatible guest. The R5 transition program remains separate."""
from pathlib import Path
import contextlib,io
f=Path('trap.py').read_text()
cases=[(0xd2,vl,typ,start) for vl,typ,start in
 [(8,'e16,m1',0),(8,'e8,mf2',0),(16,'e8,m2',0),(8,'e8,m1',0),
 (15,'e8,m1',0),(0,'e8,m1',0),(16,'e8,m1',1),(16,'e8,m1',16)]]+[(0xd0,16,'e8,m1',0)]
with contextlib.redirect_stdout(io.StringIO()) as buf:
    exec(f[:f.index('cases=')]+f[f.index('for i,(op,vl,typ,start)'):])
print(buf.getvalue().replace('int main(void)','static int traps(void)'))
A=[-128]*16
B=[127]*16
X=list(range(-8,8))
Y=[-1,2,-3,4,-5,6,-7,8]+[-128,127]*4
zero=[0]*16
data=[A,B,X,Y,zero,[1]*8+[2]*8]
asm=['li t0,0x600','csrs mstatus,t0','csrwi vstart,0','mv t1,%[dst]']
expect=[]
def load(reg,k):
    asm.extend([f'addi t0,%[src],{16*k}',f'vl1re8.v v{reg},(t0)'])
def op(d=3,a=1,b=2,c=0xd2):
    asm.append('.word '+hex((c<<24)|(b<<20)|(a<<15)|(d<<7)|87))
def save(d,v,hi=0):
    asm.extend([f'vs1r.v v{d},(t1)','addi t1,t1,16'])
    expect.extend([v&0xffffffff,hi&0xffffffff,0,0])
def dot(x,y):return sum(i*j for i,j in zip(x,y))
for i,(a,b,d) in enumerate([(0,0,3),(0,1,1),(1,1,2),(4,1,31),(2,3,3),(5,5,0)]):
    asm.append('vsetivli zero,16,e8,m1,'+('tu,mu' if i%2 else 'ta,ma'))
    load(1,a);load(2,b)
    op(d);save(d,dot(data[a],data[b]))
load(31,2);op(31,31,31);save(31,dot(X,X))
load(1,5);load(2,5)
# dot16 = 40, followed immediately by dot16 using all 16 bytes of that result.
op();op(3,3,2);save(3,40)
asm+=['li t2,3','1:','vsetivli zero,8,e8,m1,ta,ma']
op(c=0xe6);save(3,8)
asm+=['vsetivli zero,16,e8,m1,ta,ma']
op();save(3,40)
asm+=['vsetivli zero,8,e8,m1,ta,ma']
op(c=0xce);save(3,48,16)
asm+=['addi t2,t2,-1','bnez t2,1b','j 2f','.word 0xd22081d7','2:','vadd.vv v6,v1,v2']
expect.extend(expect[-12:]*2)
print('static const uint8_t input7[][16] __attribute__((aligned(16)))={'+','.join('{'+','.join(str(v&255) for v in x)+'}' for x in data)+'};')
print('static const uint32_t exp7[]={'+','.join(map(str,expect))+'};')
print('static uint32_t got[sizeof(exp7)/4] __attribute__((aligned(16)));')
print('int main(void){ asm volatile(')
for l in asm:print('"'+l+'\\n"')
print(r''' : :[src]"r"(input7),[dst]"r"(got):"t0","t1","t2","memory");
 for(unsigned i=0;i<sizeof(got)/4;i++)if(exp7[i]!=got[i])return 10+i;
 if(traps())return 2;
 printf("R7 PASS 17 vectors 9 traps\n");return 0;}''')
