// One group of two query heads sharing a KV head. Both reductions keep source order.
static float headScores2[STEPS] __attribute__((aligned(64)));
static NI float denom(float *p,int n,float mx){
 vfloat32m1_t sum=seed(0.f);
 int t=0;
 for(;t+16<=n;t+=16){
    V u=exp8(sub(load8(p+t,8),mx,8),8);
    V v=exp8(sub(load8(p+t+8,8),mx,8),8);
    store8(p+t,u,8);store8(p+t+8,v,8);
    sum=__riscv_vfredosum(u,sum,8);
    sum=__riscv_vfredosum(v,sum,8);
 }
 for(;t<n;t+=8){
    size_t m=__riscv_vsetvl_e32m2(n-t);
    V u=exp8(sub(load8(p+t,m),mx,m),m);
    store8(p+t,u,m);sum=__riscv_vfredosum(u,sum,m);
 }
 return scalar(sum);
}
static NI void pair_heads(int l,int kh,const float *query,float *out,int n){
 vfloat32m1_t ma=seed(-1e30f),mb=seed(-1e30f);
 for(int t=0;t<n;t+=8){
   size_t m=__riscv_vsetvl_e32m2(n-t);
   V a=__riscv_vfmv_v_f_f32m2(0.f,m),b=a;
   #pragma GCC unroll 8
   for(int j=0;j<8;j++){
     V z=load8(keys[l][t/8][kh+j],m);
     a=add(a,mul(z,query[j],m),m);
     b=add(b,mul(z,query[j+8],m),m);
   }
   a=mul(a,0.3535533905932738f,m);b=mul(b,0.3535533905932738f,m);
   store8(scores+t,a,m);store8(headScores2+t,b,m);
   ma=__riscv_vfredmax(a,ma,m);mb=__riscv_vfredmax(b,mb,m);
 }
 float sa=denom(scores,n,scalar(ma)),sb=denom(headScores2,n,scalar(mb));
 V x=__riscv_vfmv_v_f_f32m2(0.f,8),y=x;
 for(int t=0;t<n;t++){
    V z=load8(&vals[l][t][kh],8);
    x=add(x,mul(z,scores[t]/sa,8),8);
    y=add(y,mul(z,headScores2[t]/sb,8),8);
 }
 store8(out,x,8);store8(out+8,y,8);
}
