// n <= 8. QK along time, softmax along heads, Value along features.
static NI void across(int l,const float *query,float *out,int n){
 float sc[8][8] __attribute__((aligned(64))),mx[8];
 for(int h=0;h<8;h+=2){
    V a=__riscv_vfmv_v_f_f32m2(0.f,n),b=a;
    #pragma GCC unroll 8
    for(int j=0;j<8;j++){
       V z=load8(keys[l][0][h*4+j],n);
       a=add(a,mul(z,query[h*8+j],n),n);
       b=add(b,mul(z,query[h*8+8+j],n),n);
    }
    a=mul(a,0.3535533905932738f,n);b=mul(b,0.3535533905932738f,n);
    __riscv_vsse32(&sc[0][h],32,a,n);
    __riscv_vsse32(&sc[0][h+1],32,b,n);
    mx[h]=scalar(__riscv_vfredmax(a,seed(-1e30f),n));
    mx[h+1]=scalar(__riscv_vfredmax(b,seed(-1e30f),n));
 }
 V top=load8(mx,8),sum=__riscv_vfmv_v_f_f32m2(0.f,8);
 for(int t=0;t<n;t++){
    V e=exp8(sub(load8(sc[t],8),top,8),8);
    store8(sc[t],e,8);
    sum=add(sum,e,8);
 }
 for(int t=0;t<n;t++)store8(sc[t],__riscv_vfdiv(load8(sc[t],8),sum,8),8);
 for(int h=0;h<8;h+=2){
    V a=__riscv_vfmv_v_f_f32m2(0.f,8),b=a;
    for(int t=0;t<n;t++){
      V z=load8(&vals[l][t][h*4],8);
      a=add(a,mul(z,sc[t][h],8),8);
      b=add(b,mul(z,sc[t][h+1],8),8);
    }
    store8(out+h*8,a,8);store8(out+h*8+8,b,8);
 }
}
