"""One real head at a validated snapshot. Measure QK / exponential+sum / value."""
import sys,struct
from pathlib import Path
from inputs import host,run as archive
src=(host()/'0.c').read_text()
n=int(sys.argv[1])
assert n in (8,128)
kv=(archive('trace')/'kv').read_bytes()
z=struct.unpack_from('<%df'%(16+64*n),kv,0 if n==8 else 64+256*8)
def data(name,v):
    print('static float '+name+' __attribute__((aligned(32)))={'+','.join(x.hex()+'f' for x in v)+'};')
print(src[:src.index('static __attribute__((noinline)) void rvvout')],'\n#endif')
print(src[src.index('static float ex('):src.index('#ifdef HOST_TEST\nstatic int qround')])
print('#define N',n)
data('query[8]',z[:8])
data('ref[8]',z[8:16])
data('old[N*32]',z[16:16+32*n])
data('values[N*32]',z[16+32*n:])
data('kt[N*32]',[z[16+(t+j)*32+k] for t in range(0,n,8) for k in range(32) for j in range(8)])
print('static float scores[N],y[8];')
h=Path('round2/common.h').read_text()
print(h[:h.index('static NI void swiglu')])
print(h[h.index('static NI float qk8'):h.index('static NI int argmax')].replace('keys[l][t/8][kh+j]','kt+32*t+8*(kh+j)'))
print(src[src.index('static void value8'):src.index('#endif\nstatic void forward')])
print(r'''
static NI float oldq(int n){
 float mx=-1e30f;
 for(int t=0;t<n;t++){
    float a=0;
    for(int j=0;j<8;++j)a+=query[j]*old[t*32+j];
    a*=0.3535533905932738f;scores[t]=a;if(a>mx)mx=a;
 }
 return mx;
}
static NI float olds(float mx,int n){
 float s=0;
 for(int i=0;i<n;i++){scores[i]=ex(scores[i]-mx);s+=scores[i];}
 return s;
}
static NI void oldv(float sum,int n){
 for(int j=0;j<8;++j){
    float a=0;
    for(int t=0;t<n;++t)a+=(scores[t]/sum)*values[t*32+j];
    y[j]=a;
 }
}
static unsigned long c[2][2][3];
static volatile int len=N;
int main(void){
 enable();
 for(int r=0;r<2;r++)for(int k=0;k<2;k++){
   int m=k^r,n=len;
   uint64_t a=cycles();
   float mx=m?qk8(0,0,query,n):oldq(n);
   uint64_t b=cycles();
   float sum=m?soft(n,mx):olds(mx,n);
   uint64_t d=cycles();
   if(m)value8(y,sum,scores,values,n);else oldv(sum,n);
   c[r][m][2]=cycles()-d;c[r][m][1]=d-b;c[r][m][0]=b-a;
   for(int i=0;i<8;i++)if(y[i]!=ref[i])return 1;
 }
 for(int r=0;r<2;r++)for(int m=0;m<2;m++)
   printf("%d%d %lu %lu %lu\n",r,m,c[r][m][0],c[r][m][1],c[r][m][2]);
 return 0;
}''')
