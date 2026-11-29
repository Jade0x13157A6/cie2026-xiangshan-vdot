#!/usr/bin/env python3
"""Stage4 fullblock A/B + post-timing stage profile. No hardware changes."""
import argparse, re
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot')
p.add_argument('--apply',action='store_true')
a=p.parse_args()
apps=a.root/'xs-env/nexus-am/apps'
src=apps/'vdot-real-int8-fusedacc'; dst=apps/'vdot-real-int8-fullblock'
if dst.exists(): raise SystemExit(f'Refusing overwrite: {dst}')
s=(src/'vdot_real_int8_opt.c').read_text()
def rep(s,old,new):
    if s.count(old)!=1: raise SystemExit(f'Expected unique anchor {old!r}: {s.count(old)}')
    return s.replace(old,new,1)
# Construct a tile-major loop across both 16-row blocks, with independent weight pointers.
lines=['mv t0, %[a]','mv t1, %[w0]','mv t2, %[w1]','mv t4, %[dest]','li t3, 8','vsetivli zero, 2, e32, m1, ta, ma']
lines += [f'vmv.v.i v{i}, 0' for i in range(8,24)]
lines += ['vsetivli zero, 8, e8, m1, ta, ma','1:','vle8.v v1, (t0)']
for b,ptr in enumerate(['t1','t2']):
    for g in range(2):
        lines += [f'vl4re8.v v4, ({ptr})',f'addi {ptr}, {ptr}, 64']
        for k in range(4):
            vd=8+b*8+g*4+k
            word=0xee008057 | ((4+k)<<20) | (vd<<7)
            assert (word>>26)==59 and ((word>>15)&31)==1 and ((word>>7)&31)==vd
            lines += [f'.word 0x{word:08x}']
lines += ['addi t0, t0, 8','addi t3, t3, -1','bnez t3, 1b','vsetivli zero, 2, e32, m1, ta, ma']
for i in range(8,24): lines += [f'vse32.v v{i}, (t4)','addi t4, t4, 8']
asm='\n'.join('    "'+l+'\\n"' for l in lines)
k='''#ifdef HOST_TEST
static void sparse_tiled_layer0_fullblock(const int8_t *input) {
  sparse_tiled_layer0_fusedacc_input(input);
}
#else
static __attribute__((noinline)) void sparse_tiled_layer0_fullblock(const int8_t *input) {
  const uint8_t *w0=&e2e_tile_w0_aligned[0][0][0][0];
  const uint8_t *w1=&e2e_tile_w0_aligned[1][0][0][0];
  int32_t *dest=&sparse_tile_out[0];
  asm volatile(
'''+asm+'''
    :
    : [a] "r"(input), [w0] "r"(w0), [w1] "r"(w1), [dest] "r"(dest)
    : "t0", "t1", "t2", "t3", "t4", "memory");
}
#endif
'''
m=re.search(r'^static __attribute__\(\(noinline\)\) int e2e_fusedacc_one_sample\(int sample\) \{\n.*?^\}',s,re.M|re.S)
if not m: raise SystemExit('FusedAcc inference not found')
base=m.group()
new=rep(rep(base,'e2e_fusedacc_one_sample','e2e_fullblock_one_sample'),'sparse_tiled_layer0_fusedacc_input','sparse_tiled_layer0_fullblock')
s=rep(s,base,base+'\n\n'+k+'\n'+new)
# Preserve existing verification of raw dots, quantized hidden, and all logits.
start=s.index('static uint64_t pairacc_time_batch(')
head,tail=s[:start],s[start:]
if tail.count('e2e_pairacc_one_sample(sample)')!=2 or tail.count('e2e_fusedacc_one_sample(sample)')!=2:
    raise SystemExit('Unexpected A/B dispatch')
tail=tail.replace('e2e_fusedacc_one_sample(sample)','e2e_fullblock_one_sample(sample)').replace('e2e_pairacc_one_sample(sample)','e2e_fusedacc_one_sample(sample)')
tail=rep(tail,'if(mode) sparse_tiled_layer0_align16_pairacc_input(real_input[sample]);\n      else sparse_tiled_layer0_fusedacc_input(real_input[sample]);','if(mode) sparse_tiled_layer0_fusedacc_input(real_input[sample]);\n      else sparse_tiled_layer0_fullblock(real_input[sample]);')
tail=tail.replace('S24-FUSEDACC','S24-FULLBLOCK').replace('fusedacc=%llu pairacc=%llu','fullblock=%llu fusedacc=%llu').replace('mode?"pairacc":"fusedacc"','mode?"fusedacc":"fullblock"')
# Only annotate functions that the new harness no longer calls, not global warning flags.
for name in ['e2e_pairacc_one_sample','e2e_u32_specialized_one_sample']:
    old=f'static __attribute__((noinline)) int {name}('
    if old in head: head=rep(head,old,f'static __attribute__((noinline, unused)) int {name}(')
# Instrument separate, untimed relative to the A/B experiment. Same GEMVs and arithmetic.
profile='''static int fullblock_profile(const int *checksums) {
  for(int mode=0;mode<2;++mode) {
    for(int round=0;round<3;++round) {
      uint64_t part[4]={0,0,0,0};
      int checksum=0;
      for(int sample=0;sample<REAL_TEST_COUNT;++sample) {
        uint64_t t0=cycle_now();
        if(mode) sparse_tiled_layer0_fusedacc_input(real_input[sample]);
        else sparse_tiled_layer0_fullblock(real_input[sample]);
        uint64_t t1=cycle_now();
        for(int i=0;i<32;++i) act[i]=(int8_t)requant_u32_exact(sparse_tile_out[i]+real_bias0[i]);
        uint64_t t2=cycle_now();
        sparse_tiled_layer1_fusedacc();
        uint64_t t3=cycle_now();
        int best=0;
        int32_t best_logit=sparse_tile_out[0]+real_bias1[0];
        for(int i=1;i<10;++i) {
          int32_t logit=sparse_tile_out[i]+real_bias1[i];
          if(logit>best_logit){best=i;best_logit=logit;}
        }
        uint64_t t4=cycle_now();
        part[0]+=t1-t0;part[1]+=t2-t1;part[2]+=t3-t2;part[3]+=t4-t3;
        if(best!=real_pred[sample]) return 1;
        checksum+=best;
      }
      if(checksum!=checksums[mode]) return 1;
      printf("S24-FULLBLOCK PROFILE mode=%s round=%d layer0=%llu quant=%llu layer1=%llu argmax=%llu\\n",
        mode?"fusedacc":"fullblock",round,(unsigned long long)part[0],(unsigned long long)part[1],
        (unsigned long long)part[2],(unsigned long long)part[3]);
    }
  }
  return 0;
}
'''
tail=rep(tail,'static int e2e_benchmark(void){',profile+'\nstatic int e2e_benchmark(void){')
tail=rep(tail,'  printf("S24-FULLBLOCK ALL PASS', '  if(fullblock_profile(checksums)){printf("S24-FULLBLOCK FAIL profile\\n");return 1;}\n  printf("S24-FULLBLOCK ALL PASS')
s=head+tail
mk=rep((src/'Makefile').read_text(),'NAME = vdot-real-int8-fusedacc','NAME = vdot-real-int8-fullblock')
w=(src/'real_weights.h').read_bytes()
if not w: raise SystemExit('Empty weights')
print('Fullblock: 16 independent accumulators v8-v23, 16 ACC per tile, 8 activation loads per image (was 16).')
print('A/B: 3 warmup + 5 measured rounds; 3 separate instrumented profiles per mode.')
if a.apply:
    dst.mkdir()
    (dst/'vdot_real_int8_opt.c').write_text(s)
    (dst/'Makefile').write_text(mk)
    (dst/'real_weights.h').write_bytes(w)
    print('APPLY PASS:',dst)
else: print('DRY RUN PASS: no files changed. Re-run with --apply.')
