"""Generate deterministic short Difftest, directed aliases and chained writes."""
import sys
n=int(sys.argv[1])
print(r'''
#include <klib.h>
#include <stdint.h>
static const unsigned long src[2] __attribute__((aligned(16)))={0x807f0304ff020108UL,0xc953};
static unsigned long out[256][2] __attribute__((aligned(16)));
int main(void){const unsigned long *ptr=src;unsigned long *dst=out[0];
 asm volatile("li t0,0x600\ncsrs mstatus,t0\ncsrwi vstart,0\nvsetivli zero,8,e8,m1,ta,ma\n"
''')
x=0x807f0304ff020108
a=x.to_bytes(8,'little',signed=False)
a=[i if i<128 else i-256 for i in a]
expected=[]
for i in range(n):
    d=i%32
    m=i//32%4
    s1=d if i%4 in (0,1) else (d+1)%32
    s2=d if i%4 in (0,2) else (d+2)%32
    word=([0xe6,0xca,0xea,0xee][m]<<24)|(s2<<20)|(s1<<15)|(d<<7)|87
    times=32 if i%32==31 and m%2 else 1
    for r in sorted({s1,s2,d}):
        print(f'"vl1re8.v v{r}, (%0)\\n"')
    print(f'".rept {times}\\n.word {word:#x}\\n.endr\\nvs1r.v v{d}, (%1)\\naddi %1,%1,16\\n"')
    sel=[0,1,4,6,0,3,6,7] if m>=2 else list(range(8))
    val=0
    for lane in range(2 if m>=2 else 1):
        dot=sum(a[sel[j]]*a[j] for j in (range(4*lane,4*lane+4) if m>=2 else range(8)))
        val|=((dot*times+((x>>(32*lane)) if m%2 else 0))&0xffffffff)<<(32*lane)
    expected.append(hex(val)+'UL')
print(r''': "+&r"(ptr), "+&r"(dst) :: "t0","memory");
static const unsigned long ref[]={''',','.join(expected),r'''};
for(int i=0;i<sizeof(ref)/sizeof(ref[0]);i++)if(out[i][0]!=ref[i]||out[i][1]){printf("FAIL %d\n",i);return 1;}
printf("REG PASS %d\n",(int)(sizeof(ref)/sizeof(ref[0])));return 0;}''')
