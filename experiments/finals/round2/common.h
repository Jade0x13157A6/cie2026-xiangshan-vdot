#include <riscv_vector.h>
// Keep each dot, softmax denominator and squared norm in scalar evaluation order.
typedef vfloat32m2_t V;
#define load8 __riscv_vle32_v_f32m2
#define store8 __riscv_vse32_v_f32m2
#define mul __riscv_vfmul
#define add __riscv_vfadd
#define sub __riscv_vfsub
#define scalar __riscv_vfmv_f_s_f32m1_f32
#define seed(x) __riscv_vfmv_s_f_f32m1(x,1)
#define NI __attribute__((noinline))
static inline V exp8(V a,size_t n){
 a=__riscv_vfmax(__riscv_vfmin(a,80.f,n),-80.f,n);
 V t=mul(a,1.4426950408889634f,n);
 V bias=__riscv_vfmerge(__riscv_vfmv_v_f_f32m2(-.5f,n),.5f,__riscv_vmfge(t,0.f,n),n);
 vint32m2_t k=__riscv_vfcvt_rtz_x_f_v_i32m2(add(t,bias,n),n);
 V r=sub(a,mul(__riscv_vfcvt_f(k,n),0.6931471805599453f,n),n);
 V p=add(mul(r,.0013888889f,n),.0083333333f,n);
 p=add(mul(r,p,n),.0416666667f,n);
 p=add(mul(r,p,n),.1666666667f,n);
 p=add(mul(r,p,n),.5f,n);
 p=add(mul(r,p,n),1.f,n);
 p=add(mul(r,p,n),1.f,n);
 return mul(__riscv_vreinterpret_v_i32m2_f32m2(__riscv_vsll(__riscv_vadd(k,127,n),23,n)),p,n);
}
static NI void swiglu(void){
 for(int i=0;i<172;i+=8){
   size_t n=__riscv_vsetvl_e32m2(172-i);
   V a=load8(h+i,n);
   V b=add(exp8(__riscv_vfneg(a,n),n),1.f,n);
   store8(h+i,mul(__riscv_vfdiv(a,b,n),load8(g+i,n),n),n);
 }
}
static NI void rms(float *o,const float *a,const float *w){
 vfloat32m1_t sum=seed(0.f);
 for(int i=0;i<64;i+=8){
   V v=load8(a+i,8);
   sum=__riscv_vfredosum(mul(v,v,8),sum,8);
 }
 float s=1.0f/sq(scalar(sum)/64.f+1e-5f);
 for(int i=0;i<64;i+=8)store8(o+i,mul(mul(load8(a+i,8),s,8),load8(w+i,8),8),8);
}
static NI void rope(float *a,int n,int pos){
 vfloat32m1_t c=__riscv_vle32_v_f32m1(rope_c+pos*4,4);
 vfloat32m1_t s=__riscv_vle32_v_f32m1(rope_s+pos*4,4);
 for(int i=0;i<n;i+=8){
   vfloat32m1x2_t z=__riscv_vlseg2e32_v_f32m1x2(a+i,4);
   vfloat32m1_t u=__riscv_vget_v_f32m1x2_f32m1(z,0),b=__riscv_vget_v_f32m1x2_f32m1(z,1);
   z=__riscv_vset_v_f32m1_f32m1x2(z,0,sub(mul(u,c,4),mul(b,s,4),4));
   z=__riscv_vset_v_f32m1_f32m1x2(z,1,add(mul(u,s,4),mul(b,c,4),4));
   __riscv_vsseg2e32(a+i,z,4);
 }
}
// Eight time lanes per tile. Consecutive dimensions occupy adjacent 32-byte rows.
static NI float qk8(int l,int kh,const float *query,int count){
 vfloat32m1_t top=seed(-1e30f);
 for(int t=0;t<count;t+=8){
   size_t n=__riscv_vsetvl_e32m2(count-t);
   V acc=__riscv_vfmv_v_f_f32m2(0.f,n);
   for(int j=0;j<8;j++)acc=add(acc,mul(load8(keys[l][t/8][kh+j],n),query[j],n),n);
   acc=mul(acc,0.3535533905932738f,n);
   store8(scores+t,acc,n);
   top=__riscv_vfredmax(acc,top,n);
 }
 return scalar(top);
}
static NI float soft(int count,float mx){
 vfloat32m1_t sum=seed(0.f);
 for(int t=0;t<count;t+=8){
   size_t n=__riscv_vsetvl_e32m2(count-t);
   V z=exp8(sub(load8(scores+t,n),mx,n),n);
   store8(scores+t,z,n);
   sum=__riscv_vfredosum(z,sum,n);
 }
 return scalar(sum);
}
static NI int argmax(const float *a){
 V best=load8(a,8);
 for(int i=8;i<512;i+=8)best=__riscv_vfmax(best,load8(a+i,8),8);
 float top=scalar(__riscv_vfredmax(best,seed(a[0]),8));
 for(int i=0;i<512;i+=8){
   long pos=__riscv_vfirst(__riscv_vmfeq(load8(a+i,8),top,8),8);
   if(pos>=0)return i+pos;
 }
 return 0;
}
static NI void residual(void){
 for(int i=0;i<64;i+=8)store8(x+i,add(load8(x+i,8),load8(pout+i,8),8),8);
}
