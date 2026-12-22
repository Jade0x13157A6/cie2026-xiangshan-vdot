"""Isolate single-head value accumulation at short and long context."""
import sys
n=int(sys.argv[1])
assert 1<=n<=512
print('#define N',n)
print(r'''
#include <klib.h>
#include <stdint.h>
static float v[N][32] __attribute__((aligned(16))),s[N],out[3][8],tmp[N];
#define NI __attribute__((noinline,noclone))
static NI void orig(float *y,float sum){
 for(int j=0;j<8;j++){float a=0;for(int t=0;t<N;t++)a+=(s[t]/sum)*v[t][j];y[j]=a;}
}
static NI void norm(float *y,float sum){
 for(int t=0;t<N;t++)tmp[t]=s[t]/sum;
 for(int j=0;j<8;j++){float a=0;for(int t=0;t<N;t++)a+=tmp[t]*v[t][j];y[j]=a;}
}
static NI void vec(float *y,float sum){
 const float *p=s,*q=v[0];long n=N;
 asm volatile("vsetivli zero,8,e32,m2,ta,ma\nvmv.v.i v8,0\n"
 "1: flw ft0,0(%0)\nvle32.v v10,(%1)\nfdiv.s ft0,ft0,%4\n"
 "addi %0,%0,4\naddi %1,%1,128\naddi %2,%2,-1\n"
 "vfmul.vf v10,v10,ft0\nvfadd.vv v8,v8,v10\nbnez %2,1b\nvse32.v v8,(%3)\n"
 :"+&r"(p),"+&r"(q),"+&r"(n):"r"(y),"f"(sum):"memory","ft0");
}
static unsigned long c[3][3],ins[3][3];
#define READ(reg,x) asm volatile("csrr %0," #reg:"=r"(x)::"memory")
int main(void){
 asm volatile("li t0,0x6600\ncsrs mstatus,t0\ncsrwi fcsr,0\ncsrwi vstart,0":::"t0","memory");
 float sum=0;
 for(int t=0;t<N;t++){s[t]=(t%17+1)*0.043f;sum+=s[t];for(int j=0;j<8;j++)v[t][j]=(t*7+j*3)%23-11;}
 void (*fn[])(float*,float)={orig,norm,vec};
 for(int r=0;r<3;r++)for(int k=0;k<3;k++){
   int m=(r+k)%3;unsigned long a,b,u,w;
   READ(minstret,u);READ(mcycle,a);fn[m](out[m],sum);READ(mcycle,b);READ(minstret,w);
   c[r][m]=b-a;ins[r][m]=w-u;
 }
 for(int m=0;m<3;m++){
   for(int j=0;j<8;j++)if(out[m][j]!=out[0][j])return 1;
   printf("VALUE n=%d m=%d c=%lu,%lu,%lu i=%lu,%lu,%lu\n",N,m,c[0][m],c[1][m],c[2][m],ins[0][m],ins[1][m],ins[2][m]);
 }
 return 0;
}''')
