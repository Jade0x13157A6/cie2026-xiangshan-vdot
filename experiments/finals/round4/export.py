"""Generate the actual selected assembly with a small C interface. No new layout."""
import resident,sys
def header():
    print('''#pragma once
#include <stdint.h>
/* VLEN=128, VS enabled, vstart=0, FP32 RNE. Scalar ABI, vector registers clobbered.
 * VDOT2ACC.VV 0xce000057. Scales and output have exactly rows entries.
 * Use round3/export.py --pack ROWS K INPUT OUTPUT to zero pad and stripe W.
 * Pad the activation to kp=(K+15)&~15 bytes. Align W to 128 B for best results.
 * Signed INT8 data, modular INT32 dots. FP32 result = (dot * row_scale) * a_scale.
 * Required dimensions are 0 < K <= INT32_MAX-15 and 0 < rows <= INT32_MAX-15.
 */''')
    for m in ['zero','loop']:
        print(resident.emit(m).replace('void '+m+'(','void shanhai_dot2_'+m+'(').replace('noinline','unused,noinline'))
    print('''static inline int shanhai_gemv_f32(const int8_t *a, const uint8_t *w, float *out,
                                   int k, const float *s, float a_scale, int rows) {
    if(k<=0 || rows<=0 || k>INT32_MAX-15 || rows>INT32_MAX-15)return -1;
    int kp=(k+15)&~15;
    if(kp==64)shanhai_dot2_zero(a,w,out,kp,s,a_scale,rows);
    else shanhai_dot2_loop(a,w,out,kp,s,a_scale,rows);
    return 0;
}''')
if __name__=='__main__':header()
