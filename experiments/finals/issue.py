"""Time equal-size bursts, varying number of independent chains."""
print(r'''
#include <klib.h>
#include <stdint.h>
static const unsigned long src[2] __attribute__((aligned(16)))={0x0101010101010101UL,0xc953};
static unsigned long z[2] __attribute__((aligned(16))),c[2][4][3];
int main(void){
 asm volatile("li t0,0x600\ncsrs mstatus,t0\ncsrwi vstart,0\nvsetivli zero,8,e8,m1,ta,ma\n"
 "vl1re8.v v1,(%0)\nvl1re8.v v2,(%0)\n"::"r"(src):"t0","memory");
 for(int r=0;r<3;r++)for(int k=0;k<8;k++){
 unsigned long a,b;
 switch((k+3*r)%8){''')
for m in range(2):
 for j,n in enumerate([1,2,4,8]):
    print(f'case {m*4+j}: asm volatile(')
    for i in range(n): print(f'"vmv.v.i v{8+i},0\\n"')
    print('"csrr %0,mcycle\\n.rept 16\\n"')
    for i in range(8):
        word=((0xee if m else 0xca)<<24)|0x208057|((8+i%n)<<7)
        print(f'".word {word:#x}\\n"')
    print(r'''".endr\nvs1r.v v8,(%2)\nfence rw,rw\ncsrr %1,mcycle\n"
    :"=&r"(a),"=&r"(b):"r"(z):"memory");''')
    expected=((4+(4<<32)) if m else 8)*(128//n)
    print(f'if(z[0]!={expected}UL||z[1])return 1;\nc[{m}][{j}][r]=b-a;break;')
print(r'''}}
for(int m=0;m<2;m++){for(int j=0;j<4;j++){printf("%d %d %lu %lu %lu\n",m,1<<j,c[m][j][0],c[m][j][1],c[m][j][2]);}}return 0;}''')
