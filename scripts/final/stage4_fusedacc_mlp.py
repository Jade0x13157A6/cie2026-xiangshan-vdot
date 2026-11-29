#!/usr/bin/env python3
"""Create A/B MLP benchmark from the exact PairAcc source; no RTL changes."""
import argparse
import re
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--root', type=Path, default=Path.home()/'work/xiangshan-vdot')
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
apps = a.root/'xs-env/nexus-am/apps'
src = apps/'vdot-real-int8-pairacc'
dst = apps/'vdot-real-int8-fusedacc'
if dst.exists():
    raise SystemExit(f'Refusing overwrite: {dst}')
s = (src/'vdot_real_int8_opt.c').read_text()

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f'Expected unique anchor: {old!r}; found {text.count(old)}')
    return text.replace(old, new, 1)

def get_function(name):
    # The first definition is the actual RISC-V kernel, not HOST_TEST fallback.
    m = re.search(r'^static __attribute__\(\(noinline\)\) (?:void|int) '+name+r'\([^\n]*\) \{\n.*?^\}', s, re.M|re.S)
    if not m:
        raise SystemExit(f'Missing function: {name}')
    return m.group()

def fused_kernel(old, new, pairs):
    f = get_function(old).replace(old, new, 1)
    words = []
    def rewrite(m):
        word = int(m[1], 16)
        if (word & 0xfe00707f) != 0xea000057:
            raise SystemExit(f'Unexpected old sparse instruction {word:#x}')
        vd = (word >> 7) & 31
        if not (16 <= vd < 16+pairs or 24 <= vd < 24+pairs):
            raise SystemExit(f'Unexpected temporary destination v{vd}')
        acc = 8 + vd % 8
        new_word = (word & ~(0xfc000000 | (31<<7))) | (0x3b<<26) | (acc<<7)
        words.append(acc)
        return f'.word 0x{new_word:08x}'
    f = re.sub(r'\.word 0x([0-9a-fA-F]{8})', rewrite, f)
    if words != list(range(8,8+pairs))*2:
        raise SystemExit(f'Unexpected dot order {words}')
    # Drop both ordinary VADD groups and their e32 configuration.
    f, n = re.subn(r'^\s*"vadd\.vv [^\n]*\n', '', f, flags=re.M)
    if n != 2*pairs:
        raise SystemExit(f'Expected {2*pairs} adds, got {n}')
    # Keep e32 for zero initialization. Set e8 once before inner loop;
    # return to e32 only once after the loop for output stores.
    e8 = '    "vsetivli zero, 8, e8, m1, ta, ma\\n"\n'
    e32 = '    "vsetivli zero, 2, e32, m1, ta, ma\\n"\n'
    f = replace_once(f, '    "1:\\n"\n'+e8, e8+'    "1:\\n"\n')
    if f.count(e32) != 2:
        raise SystemExit('Unexpected e32 setup count')
    first = f.index(e32)
    f = f[:first+len(e32)] + f[first+len(e32):].replace(e32, '', 1)
    f = replace_once(f, '    "bnez t3, 1b\\n"\n', '    "bnez t3, 1b\\n"\n'+e32)
    print(f'{new}: {len(words)} static ACC instructions; {n} VADD removed per loop iteration')
    return f

k0 = fused_kernel('sparse_tiled_layer0_align16_pairacc_input','sparse_tiled_layer0_fusedacc_input',8)
k1 = fused_kernel('sparse_tiled_layer1_align16_vsetcut','sparse_tiled_layer1_fusedacc',5)
infer = get_function('e2e_pairacc_one_sample').replace('e2e_pairacc_one_sample','e2e_fusedacc_one_sample',1).replace('sparse_tiled_layer0_align16_pairacc_input','sparse_tiled_layer0_fusedacc_input',1).replace('sparse_tiled_layer1_align16_vsetcut','sparse_tiled_layer1_fusedacc',1)
anchor = '/* Same exact model and second-layer GEMV, only layer-0 vector accumulation changes. */'
new = '''/* Stage 4: fused sparse dot + dual int32 accumulation, same weights/layout. */
#ifdef HOST_TEST
static void sparse_tiled_layer0_fusedacc_input(const int8_t *input) {
  sparse_tiled_layer0_align16_pairacc_input(input);
}
static void sparse_tiled_layer1_fusedacc(void) {
  sparse_tiled_layer1_align16_vsetcut();
}
#else
'''+k0+'\n\n'+k1+'\n#endif\n\n'+infer+'\n\n'+anchor
s = replace_once(s, anchor, new)
# Reuse original validation and alternating timing harness. Mode 1 is unchanged PairAcc.
start = s.index('static uint64_t pairacc_time_batch(')
head, tail = s[:start], s[start:]
if tail.count('e2e_u32_specialized_one_sample(sample)') != 2:
    raise SystemExit('Unexpected benchmark dispatch')
tail = tail.replace('e2e_u32_specialized_one_sample(sample)','e2e_fusedacc_one_sample(sample)')
tail = replace_once(tail,'else sparse_tiled_layer0_align16_vsetcut_input(real_input[sample]);','else sparse_tiled_layer0_fusedacc_input(real_input[sample]);')
tail = tail.replace('S24-PAIRACC','S24-FUSEDACC').replace('specialized','fusedacc').replace('pairwise-layer0','pairacc')
s = head+tail
mk = replace_once((src/'Makefile').read_text(),'NAME = vdot-real-int8-pairacc','NAME = vdot-real-int8-fusedacc')
weights = (src/'real_weights.h').read_bytes()
if not weights:
    raise SystemExit('Empty weight header')
if a.apply:
    dst.mkdir()
    (dst/'Makefile').write_text(mk)
    (dst/'vdot_real_int8_opt.c').write_text(s)
    (dst/'real_weights.h').write_bytes(weights)
    print(f'APPLY PASS: {dst}')
else:
    print('DRY RUN PASS: no files changed. Re-run with --apply.')
