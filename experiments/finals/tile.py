"""Compare four kernels and a preloaded DenseACC on slices of the real W1."""
from pathlib import Path
import sys
n=int(sys.argv[1])
assert 1<=n<=22
f=Path('../../software/final/apps/vdot-stories260k-ffn/main.c').read_text()
print(f[:f.index('static __attribute__((noinline)) void sparse10')])
print(f[f.index('static const int8_t dense_w1_a'):f.index('static const int8_t dense_w3_a')])
rv=f[f.index('static __attribute__((noinline)) void rvvout'):f.index('static __attribute__((noinline)) void denseacc')]
da=f[f.index('static __attribute__((noinline)) void denseacc'):f.index('static __attribute__((noinline)) void sparse10')]
def change(fn,first,last,body):
    a=fn.index('    "'+first)
    b=fn.index('    "'+last,a)
    print(fn[:a]+''.join('    "'+line+'\\n"\n' for line in body)+fn[b:])
body=[]
for i in range(4):
    body.extend([f'lb t4, {i}(t0)','vle8.v v4, (t1)','vsext.vf2 v6, v4','vwmacc.vx v8, t4, v6','addi t1, t1, 8'])
change(rv.replace('rvvout','unroll'),'lb t4','bnez',body+['addi t0, t0, 4','addi t3, t3, -4'])
body=[]
for i in range(8):
    body.extend([f'vle8.v v{16+i}, (t1)','addi t1, t1, 8'])
for i in range(8):
    body.append(f'.word {0xca008057|((i+16)<<20)|((8+i)<<7):#x}')
change(da.replace('denseacc','preload'),'vle8.v v4','addi t0',body)
print('#define BLOCKS',n)
print(r'''
static int32_t y[176] __attribute__((aligned(16)));
static unsigned long c[5][3];
int main(void){
 enable();
 void (*fn[])(const int8_t*,const uint8_t*,int32_t*,int)={rvvdot,rvvout,unroll,denseacc,preload};
 for(int r=0;r<3;r++)for(int k=0;k<5;k++){
   int m=(k+2*r)%5;
   int t=(m==1||m==2);
   const uint8_t *w=t?dense_w1_t:dense_w1_d;
   for(int i=0;i<8*BLOCKS;i++)y[i]=123456789;
   unsigned long start=cycles();
   for(int j=0;j<BLOCKS;j++)fn[m](dense_w1_a,w+j*512,y+j*8,t?64:8);
   c[m][r]=cycles()-start;
   for(int i=0;i<8*BLOCKS;i++)if(y[i]!=dense_w1_ref[i]){printf("FAIL %d %d\n",m,i);return 1;}
 }
 for(int m=0;m<5;m++)printf("%d %lu %lu %lu\n",m,c[m][0],c[m][1],c[m][2]);
 return 0;
}''')
