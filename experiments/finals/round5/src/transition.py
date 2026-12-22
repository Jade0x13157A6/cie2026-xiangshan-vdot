"""One differential program for gaps: all modes across branches, signed and unsigned wrap, tails."""
import struct
# All activations -128, all first-row weights -128. Second row +127.
a=[-128]*8+[0]*8
w=[-128]*8+[127]*8
s=[-128]*4+[127]*4+[0x33,0x33]+[0]*6
data=bytes(v&255 for v in a+w+s)+struct.pack('<8I',0xffffffff,0x80000005,0x76543210,0x12345678,0x7ffffff8,0xfc,3,4)
def bits(op,vs):
    return hex((op<<24)|(vs<<20)|(1<<15)|(3<<7)|87)
def pair(lo,hi):return [lo&0xffffffff,hi&0xffffffff,0,0]
asm=[]
expect=[]
def put(line):asm.append(line)
def load(v,addr):put(f'addi t0,%[x],{addr}');put(f'vl1re8.v v{v},(t0)')
def check(values):
    put('vs1r.v v3,(t1)');put('addi t1,t1,16')
    expect.extend(values)
def op(byte,vs=2):put('.word '+bits(byte,vs))
put('li t0,0x600');put('csrs mstatus,t0');put('csrwi vstart,0');put('csrwi vcsr,0')
put('mv t1,%[y]');put('vsetivli zero,8,e8,m1,ta,ma')
load(1,0);load(2,16);load(4,32)
for policy in ('tu,mu','ta,ma'):
    for vl,start in [(0,0),(8,8),(3,1)]:
        load(3,48)
        put(f'vsetivli zero,{vl},e8,m1,{policy}')
        put(f'csrwi vstart,{start}')
        op(0xe6)
        put('csrr t2,vstart');put('or %[err],%[err],t2')
        check([0xffffffff,0x80000005,0x76543210,0x12345678] if start>=vl else pair(131072,0))
    put(f'vsetivli zero,8,e8,m1,{policy}')
    for code,src,n in [(0xca,2,8),(0xee,4,4),(0xce,2,8)]:
        for i,lo,hi in [(48,0xffffffff,0x80000005),(64,0x7ffffff8,0xfc)]:
            load(3,i);op(code,src)
            check(pair(lo+n*16384,hi-n*16256 if code!=0xca else 0))
    # Alternate dense/sparse producers with the new consumer. A skipped bad word
    # must not retire. This is not a direct count of branch mispredictions.
    put('li t0,14');put('1: andi t2,t0,1');put('bnez t2,2f')
    op(0xe6);op(0xca);put('j 3f');put('2:');op(0xea,4);op(0xee,4)
    put('3:');op(0xce);put('vadd.vv v6,v1,v1');put('addi t0,t0,-1');put('bnez t0,1b')
    put('j 4f');put('.word 0xffffffff');put('4:')
    check(pair(2*4*16384+8*16384,-2*4*16256-8*16256))
print('#include <stdint.h>\n#include <klib.h>')
print('static const uint8_t x[] __attribute__((aligned(16)))={'+','.join(map(str,data))+'};')
print('static const uint32_t expected[]={'+','.join(map(str,expect))+'};')
print('static uint32_t y[sizeof(expected)/4] __attribute__((aligned(16)));')
print('int main(void){unsigned long err=0; asm volatile(')
for l in asm:print(' "'+l+'\\n"')
print(r''' : [err]"+&r"(err):[x]"r"(x),[y]"r"(y):"t0","t1","t2","memory");
 if(err)return 100;
 for(unsigned i=0;i<sizeof(y)/4;i++)if(y[i]!=expected[i])return 1+i;
 printf("R5 ALL FIVE PASS\n");
 return 0;}''')
