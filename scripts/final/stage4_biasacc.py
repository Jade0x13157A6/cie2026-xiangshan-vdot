#!/usr/bin/env python3
"""Bias-initialized VDOTACC vs zero-initialized FullBlock. No RTL changes."""
import argparse, re
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot'); p.add_argument('--apply',action='store_true'); a=p.parse_args()
apps=a.root/'xs-env/nexus-am/apps'; src=apps/'vdot-real-int8-fullblock'; dst=apps/'vdot-real-int8-biasacc'
if dst.exists(): raise SystemExit(f'Refusing overwrite: {dst}')
s=(src/'vdot_real_int8_opt.c').read_text()
def rep(s,o,n):
    if s.count(o)!=1: raise SystemExit(f'Expected unique anchor {o!r}: {s.count(o)}')
    return s.replace(o,n,1)
def func(name,typ):
    m=re.search(r'^static __attribute__\(\(noinline\)\) '+typ+' '+name+r'\([^\n]*\) \{\n.*?^\}',s,re.M|re.S)
    if not m: raise SystemExit('Missing function: '+name)
    return m.group()
def kernel(old,new,pairs,layer):
    f=func(old,'void').replace(old,new,1)
    # Replace only initialization, not dot instructions or output stores.
    orig=''.join(f'    "vmv.v.i v{i}, 0\\n"\n' for i in range(8,8+pairs))
    lines=['mv t6, %[bias]']
    for i in range(8,8+pairs,4):
        count=min(4,8+pairs-i)
        assert count in (1,4)
        lines.append(f'vl{count}re8.v v{i}, (t6)')
        if i+count<8+pairs: lines.append(f'addi t6, t6, {count*16}')
    replacement=''.join(f'    "{l}\\n"\n' for l in lines)
    f=rep(f,orig,replacement)
    f=rep(f,'[dest] "r"(dest)',f'[dest] "r"(dest), [bias] "r"(stage4_bias{layer})')
    f=rep(f,'"memory");','"t6", "memory");')
    return f
base=func('e2e_fullblock_one_sample','int')
new=rep(base,'e2e_fullblock_one_sample','e2e_biasacc_one_sample')
new=rep(new,'sparse_tiled_layer0_fullblock','sparse_tiled_layer0_biasacc')
new=rep(new,'sparse_tiled_layer1_fusedacc','sparse_tiled_layer1_biasacc')
new=rep(new,'sparse_tile_out[i]+real_bias0[i]','sparse_tile_out[i]')
new=rep(new,'sparse_tile_out[0]+real_bias1[0]','sparse_tile_out[0]')
new=rep(new,'sparse_tile_out[i]+real_bias1[i]','sparse_tile_out[i]')
k='''/* Offline layout: two INT32 biases per vector, upper half zero. */
static int32_t stage4_bias0[16][4] __attribute__((aligned(64)));
static int32_t stage4_bias1[5][4] __attribute__((aligned(64)));
static int stage4_prepare_bias(void) {
  for(int i=0;i<32;++i) {
    if((int64_t)real_bias0[i]+64*16384LL>2147483647LL || (int64_t)real_bias0[i]-64*16384LL<(-2147483647LL-1)) return 1;
    stage4_bias0[i/2][i%2]=real_bias0[i];
  }
  for(int i=0;i<10;++i) {
    if((int64_t)real_bias1[i]+32*16384LL>2147483647LL || (int64_t)real_bias1[i]-32*16384LL<(-2147483647LL-1)) return 1;
    stage4_bias1[i/2][i%2]=real_bias1[i];
  }
  return 0;
}
#ifdef HOST_TEST
static void sparse_tiled_layer0_biasacc(const int8_t *input) {
  sparse_tiled_layer0_fullblock(input);
  for(int i=0;i<32;++i) sparse_tile_out[i]+=stage4_bias0[i/2][i%2];
}
static void sparse_tiled_layer1_biasacc(void) {
  sparse_tiled_layer1_fusedacc();
  for(int i=0;i<10;++i) sparse_tile_out[i]+=stage4_bias1[i/2][i%2];
}
#else
'''+kernel('sparse_tiled_layer0_fullblock','sparse_tiled_layer0_biasacc',16,0)+'\n\n'+kernel('sparse_tiled_layer1_fusedacc','sparse_tiled_layer1_biasacc',5,1)+'\n#endif\n'
s=rep(s,base,base+'\n\n'+k+'\n'+new)
start=s.index('static uint64_t pairacc_time_batch('); head,tail=s[:start],s[start:]
tail,n=re.subn(r'^static int fullblock_profile\(const int \*checksums\) \{\n.*?^\}\n','',tail,count=1,flags=re.M|re.S)
assert n==1,'Missing profile'
tail=rep(tail,'  if(fullblock_profile(checksums)){printf("S24-FULLBLOCK FAIL profile\\n");return 1;}\n','')
assert tail.count('e2e_fullblock_one_sample(sample)')==2 and tail.count('e2e_fusedacc_one_sample(sample)')==2
tail=tail.replace('e2e_fullblock_one_sample(sample)','e2e_biasacc_one_sample(sample)').replace('e2e_fusedacc_one_sample(sample)','e2e_fullblock_one_sample(sample)')
tail=rep(tail,'if(mode) sparse_tiled_layer0_fusedacc_input(real_input[sample]);\n      else sparse_tiled_layer0_fullblock(real_input[sample]);','if(mode) sparse_tiled_layer0_fullblock(real_input[sample]);\n      else sparse_tiled_layer0_biasacc(real_input[sample]);')
for layer in (0,1):
    tail=rep(tail,f'sparse_tile_out[i]!=real_dot{layer}[sample][i]',f'(int64_t)sparse_tile_out[i]!=(int64_t)real_dot{layer}[sample][i]+(mode?0:real_bias{layer}[i])')
tail=rep(tail,'  e2e_prepare_weights();','  if(stage4_prepare_bias()){printf("S24-BIASACC FAIL bias range\\n");return 1;}\n  e2e_prepare_weights();')
tail=tail.replace('S24-FULLBLOCK','S24-BIASACC').replace('fullblock=%llu fusedacc=%llu','biasacc=%llu fullblock=%llu').replace('mode?"fusedacc":"fullblock"','mode?"fullblock":"biasacc"').replace('layer0_dots_match=yes','layer0_biased_or_raw_match=yes').replace('layer1_dots_match=yes','layer1_biased_or_raw_match=yes')
head=rep(head,'static __attribute__((noinline)) int e2e_fusedacc_one_sample(','static __attribute__((noinline, unused)) int e2e_fusedacc_one_sample(')
s=head+tail
mk=rep((src/'Makefile').read_text(),'NAME = vdot-real-int8-fullblock','NAME = vdot-real-int8-biasacc')
w=(src/'real_weights.h').read_bytes(); assert w
print('Layer0: 16 zero initializations -> 4 whole-register-group bias loads.')
print('Layer1: 5 zero initializations -> 2 bias loads. Scalar bias adds removed; exact requant and argmax unchanged.')
print('A/B: same model, 3 warmup + 5 measured rounds, both layer outputs checked including bias, no profiling.')
if a.apply:
    dst.mkdir(); (dst/'vdot_real_int8_opt.c').write_text(s); (dst/'Makefile').write_text(mk); (dst/'real_weights.h').write_bytes(w); print('APPLY PASS:',dst)
else: print('DRY RUN PASS: no files changed. Re-run with --apply.')
