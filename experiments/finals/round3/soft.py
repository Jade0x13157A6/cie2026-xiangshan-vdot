"""Softmax ablation after profiling. Independent of the frozen full-model comparison."""
from pathlib import Path
import subprocess,sys
s=subprocess.check_output([sys.executable,'-B','round3/attention.py',sys.argv[1]],text=True)
s=s[:s.index('static NI void append')]
s=s[:s.index('static float newk')]
print(s[:s.index('static void value8')])
h=Path('round2/common.h').read_text()
exp=h[h.index('static inline V exp8'):h.index('static NI void swiglu')]
soft=h[h.index('static NI float soft'):h.index('static NI int argmax')]
print(exp.replace('(V a','(vfloat32m4_t a').replace(' V ',' vfloat32m4_t ').replace('exp8','exp16').replace('m2','m4'))
print(soft.replace(' soft(',' soft16(').replace(' V ',' vfloat32m4_t ').replace('exp8','exp16').replace('t+=8','t+=16').replace('m2','m4').replace('load8','__riscv_vle32_v_f32m4').replace('store8','__riscv_vse32_v_f32m4'))
print(r'''
static NI float soft2(int count,float mx){
 vfloat32m1_t sum=seed(0.f);
 int t=0;
 for(;t+16<=count;t+=16){
    V a=load8(scores+t,8),b=load8(scores+t+8,8);
    V u=exp8(sub(a,mx,8),8),v=exp8(sub(b,mx,8),8);
    store8(scores+t,u,8);store8(scores+t+8,v,8);
    sum=__riscv_vfredosum(u,sum,8);
    sum=__riscv_vfredosum(v,sum,8);
 }
 for(;t<count;t+=8){
    size_t n=__riscv_vsetvl_e32m2(count-t);
    V z=exp8(sub(load8(scores+t,n),mx,n),n);
    store8(scores+t,z,n);sum=__riscv_vfredosum(z,sum,n);
 }
 return scalar(sum);
}
''')
print(s[s.index('static void value8'):])
print(r'''
static volatile uint64_t stats[9][2];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
static float base[N],raw[N],denom;
static volatile int len=N;
static float (*const methods[3])(int,float)={soft,soft16,soft2};
int main(void){
 enable();
 int n=len;
 float mx=qk8(0,0,query,n);
 for(int i=0;i<n;++i)raw[i]=scores[i];
 for(int j=0;j<9;j++){
   int m=(j+j/3)%3;
   for(int i=0;i<n;i++)scores[i]=raw[i];
   uint64_t a=retired(),b=cycles();
   float sum=methods[m](n,mx);
   stats[j][0]=cycles()-b;stats[j][1]=retired()-a;
   if(!j){denom=sum;for(int i=0;i<n;i++)base[i]=scores[i];}
   if(sum!=denom)return 1;
   for(int i=0;i<n;i++)if(scores[i]!=base[i])return 1;
   value8(y,sum,scores,values,n);
   for(int i=0;i<8;i++)if(y[i]!=ref[i])return 1;
 }
 for(int j=0;j<9;j++)printf("soft %d %d %lu %lu\n",j,(j+j/3)%3,stats[j][0],stats[j][1]);
 return 0;
}''')
