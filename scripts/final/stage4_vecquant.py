#!/usr/bin/env python3
"""A/B: exact vector bias + requantization vs scalar FullBlock, same GEMVs."""
import argparse, re
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot'); p.add_argument('--apply',action='store_true'); a=p.parse_args()
apps=a.root/'xs-env/nexus-am/apps'; src=apps/'vdot-real-int8-fullblock'; dst=apps/'vdot-real-int8-vecquant4'
if dst.exists(): raise SystemExit(f'Refusing overwrite: {dst}')
s=(src/'vdot_real_int8_opt.c').read_text()
def rep(s,o,n):
    if s.count(o)!=1: raise SystemExit(f'Expected unique anchor {o!r}, got {s.count(o)}')
    return s.replace(o,n,1)
# 16 lanes: e32,m4 -> e16,m2 -> e8,m1. Clamp BEFORE multiplication.
# At x=11000 the unsigned intermediate fits in 32 bits and rounds above 127.
k=r'''static __attribute__((noinline)) void stage4_quant16(const int32_t *dot, const int32_t *bias, int8_t *dest) {
#ifdef HOST_TEST
  for(int i=0;i<16;++i) dest[i]=(int8_t)requant_u32_exact(dot[i]+bias[i]);
#else
  const uintptr_t zero=0, cap=11000, scale=210025, round=8388608, sat=127;
  asm volatile(
    "vsetivli zero, 16, e32, m4, ta, ma\n"
    "vle32.v v8, (%[dot])\n"
    "vle32.v v12, (%[bias])\n"
    "vadd.vv v8, v8, v12\n"
    "vmax.vx v8, v8, %[zero]\n"
    "vmin.vx v8, v8, %[cap]\n"
    "vmul.vx v8, v8, %[scale]\n"
    "vadd.vx v8, v8, %[round]\n"
    "vsrl.vi v8, v8, 24\n"
    "vmin.vx v8, v8, %[sat]\n"
    "vsetivli zero, 16, e16, m2, ta, ma\n"
    "vnsrl.wi v16, v8, 0\n"
    "vsetivli zero, 16, e8, m1, ta, ma\n"
    "vnsrl.wi v20, v16, 0\n"
    "vse8.v v20, (%[dest])\n"
    : : [dot] "r"(dot), [bias] "r"(bias), [dest] "r"(dest),
        [zero] "r"(zero), [cap] "r"(cap), [scale] "r"(scale),
        [round] "r"(round), [sat] "r"(sat)
    : "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v20", "memory");
#endif
}
static int stage4_quant_boundary(void) {
  static const int32_t x[16] __attribute__((aligned(16))) = {
    -2147483647-1,-10000,-1,0,1,39,40,41,10100,10101,10145,10999,11000,11001,100000,2147483647
  };
  static const int32_t b[16] __attribute__((aligned(16))) = {
    0,100,1,1,-1,1,-1,0,0,0,0,0,0,0,-1,0
  };
  int8_t q[16] __attribute__((aligned(16)));
  stage4_quant16(x,b,q);
  for(int i=0;i<16;++i) if(q[i]!=requant_u32_exact(x[i]+b[i])) {
    printf("S24-VECQUANT FAIL boundary i=%d got=%d expected=%d\n",i,(int)q[i],requant_u32_exact(x[i]+b[i])); return 1;
  }
  printf("S24-VECQUANT BOUNDARY PASS\n"); return 0;
}
'''
m=re.search(r'^static __attribute__\(\(noinline\)\) int e2e_fullblock_one_sample\(int sample\) \{\n.*?^\}',s,re.M|re.S)
if not m: raise SystemExit('Missing FullBlock function')
base=m.group(); new=rep(base,'e2e_fullblock_one_sample','e2e_vecquant_one_sample')
new=rep(new,'  for (int i=0;i<32;++i)\n    act[i]=(int8_t)requant_u32_exact(sparse_tile_out[i]+real_bias0[i]);','  stage4_quant16(sparse_tile_out,real_bias0,act);\n  stage4_quant16(sparse_tile_out+16,real_bias0+16,act+16);')
s=rep(s,base,base+'\n\n'+k+'\n'+new)
start=s.index('static uint64_t pairacc_time_batch('); head,tail=s[:start],s[start:]
# Remove the old noisy profiling experiment; keep only matched full-inference timing.
tail,n=re.subn(r'^static int fullblock_profile\(const int \*checksums\) \{\n.*?^\}\n', '',tail, count=1,flags=re.M|re.S)
if n!=1: raise SystemExit('Missing profile function')
tail=rep(tail,'  if(fullblock_profile(checksums)){printf("S24-FULLBLOCK FAIL profile\\n");return 1;}\n','')
if tail.count('e2e_fullblock_one_sample(sample)')!=2 or tail.count('e2e_fusedacc_one_sample(sample)')!=2: raise SystemExit('Unexpected A/B dispatch')
tail=tail.replace('e2e_fullblock_one_sample(sample)','e2e_vecquant_one_sample(sample)').replace('e2e_fusedacc_one_sample(sample)','e2e_fullblock_one_sample(sample)')
tail=rep(tail,'      if(mode) sparse_tiled_layer0_fusedacc_input(real_input[sample]);\n      else sparse_tiled_layer0_fullblock(real_input[sample]);','      sparse_tiled_layer0_fullblock(real_input[sample]);')
tail=tail.replace('S24-FULLBLOCK','S24-VECQUANT').replace('fullblock=%llu fusedacc=%llu','vecquant=%llu fullblock=%llu').replace('mode?"fusedacc":"fullblock"','mode?"fullblock":"vecquant"')
tail=rep(tail,'  e2e_prepare_weights();','  if(stage4_quant_boundary())return 1;\n  e2e_prepare_weights();')
head=rep(head,'static __attribute__((noinline)) int e2e_fusedacc_one_sample(','static __attribute__((noinline, unused)) int e2e_fusedacc_one_sample(')
s=head+tail
mk=rep((src/'Makefile').read_text(),'NAME = vdot-real-int8-fullblock','NAME = vdot-real-int8-vecquant4')
w=(src/'real_weights.h').read_bytes()
if not w: raise SystemExit('Empty weights')
# Host arithmetic check (not RTL): compare the scalar branch formula to the vector clamp formula.
for v in range(-10,11012):
    scalar=0 if v<=0 else 127 if v>=11000 else min(127,(v*210025+8388608)>>24)
    value=max(0,min(v,11000))*210025+8388608
    assert value < 2**32 and scalar==min(127,value>>24)
print('Arithmetic check PASS; unchanged GEMVs; vector bias + exact requant, 2 x 16 lanes per image.')
print('A/B: 3 warmup + 5 measured rounds; boundary + full model checks; no per-stage mcycle instrumentation.')
if a.apply:
    dst.mkdir(); (dst/'vdot_real_int8_opt.c').write_text(s); (dst/'Makefile').write_text(mk); (dst/'real_weights.h').write_bytes(w)
    print('APPLY PASS:',dst)
else: print('DRY RUN PASS: no files changed. Re-run with --apply.')
