// FP32 evaluation order is (int32 * per-row scale) * activation scale.
static __attribute__((noinline)) void dequant(float *out,const int32_t *z,const float *s,float a,int rows){
 for(int i=0;i<rows;){
   size_t n=__riscv_vsetvl_e32m4(rows-i);
   vfloat32m4_t v=__riscv_vfcvt_f(__riscv_vle32_v_i32m4(z+i,n),n);
   v=__riscv_vfmul(v,__riscv_vle32_v_f32m4(s+i,n),n);
   __riscv_vse32_v_f32m4(out+i,__riscv_vfmul(v,a,n),n);
   i+=n;
 }
}
