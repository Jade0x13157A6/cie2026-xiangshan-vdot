#!/usr/bin/env python3
"""Prepare experimental S24ACC RTL, NEMU and smoke test; no compilation."""
import argparse
import re
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--root', type=Path, default=Path.home() / 'work/xiangshan-vdot')
ap.add_argument('--apply', action='store_true', help='Write changes after all checks pass')
args = ap.parse_args()
root = args.root.resolve()
xs = root/'xs-env/XiangShan'
nm = root/'xs-env/NEMU'
app = root/'xs-env/nexus-am/apps/vdot-s24acc-smoke'
backup = root/'backups/selection-baseline-20261128-143105'
for name in ('emu', 'riscv64-nemu-interpreter-so', 'XiangShan.patch', 'NEMU.patch', 'rocket-chip.patch', 'yunsuan.patch'):
    if not (backup/name).is_file():
        raise SystemExit(f'Missing baseline backup: {backup/name}')
changes = {}

def read(p):
    return changes.get(p, p.read_text())

def replace(p, old, new):
    s = read(p)
    if s.count(old) != 1:
        raise SystemExit(f'Expected one anchor, got {s.count(old)} in {p}: {old!r}')
    changes[p] = s.replace(old, new, 1)

def after_line(p, pattern, new):
    s = read(p)
    matches = list(re.finditer(pattern, s, re.M))
    if len(matches) != 1:
        raise SystemExit(f'Expected one line matching {pattern!r} in {p}; got {len(matches)}')
    m = matches[0]
    changes[p] = s[:m.end()] + '\n' + new + s[m.end():]

# Encoding: OP-V, OPIVV, vm=1, funct6=111011 (local experimental encoding).
p = xs/'rocket-chip/src/main/scala/rocket/Instructions.scala'
s = read(p)
candidate = '1110111' + '?'*10 + '000' + '?'*5 + '1010111'
def overlaps(a, b):
    return len(a) == len(b) and all(x == y or x == '?' or y == '?' for x,y in zip(a,b))
for m in re.finditer(r'\b(?:def|val)\s+(\w+)\s*=\s*BitPat\s*\(\s*"b([01?]+)"', s):
    if overlaps(candidate, m[2]):
        raise SystemExit(f'Encoding overlaps {m[1]} in {p}')
after_line(p, r'^\s*def VDOT_S24_VV\s*=\s*BitPat\("b1110101\?{10}000\?{5}1010111"\)[ \t]*$',
           f'  def VDOT_S24_ACC_VV = BitPat("b{candidate}")')

p = xs/'yunsuan/src/main/scala/yunsuan/encoding/Opcode/VialuOpcode.scala'
if re.search(r'=\s*58\.U\b', read(p)):
    raise SystemExit('VialuOpcode 58 already in use')
after_line(p, r'^[ \t]*def vdots24\s*=\s*57\.U\(width\.W\)[ \t]*$',
           '  def vdots24acc = 58.U(width.W)')
p = xs/'yunsuan/src/main/scala/yunsuan/package.scala'
after_line(p, r'^[ \t]*def vdots24_vv\s*=.*$',
           '    def vdots24acc_vv = LiteralCat(FMT.VVV, SINT, VialuOpcode.vdots24acc) // dual INT32 accumulation')
p = xs/'src/main/scala/xiangshan/backend/decode/VecDecoder.scala'
after_line(p, r'^[ \t]*VDOT_S24_VV\s*->.*$',
           '    VDOT_S24_ACC_VV -> OPIVV(FuType.vialuF, VialuFixType.vdots24acc_vv, T, F, F),')

p = xs/'src/main/scala/xiangshan/backend/fu/wrapper/VIAluFix.scala'
replace(p, '  private val isSparseVdot = fuOpType === VialuFixType.vdots24_vv',
        '''  private val isSparseVdotAcc = fuOpType === VialuFixType.vdots24acc_vv
  private val isSparseVdot = (fuOpType === VialuFixType.vdots24_vv) || isSparseVdotAcc''')
replace(p, '  private val sparseResult = Cat(0.U((dataWidth - 64).W), sparseGroup1, sparseGroup0)',
        '''  // ACC uses two independent modulo-2^32 sums, not one 64-bit addition.
  private val sparseAcc0 = (sparseGroup0 + oldVd(31, 0))(31, 0)
  private val sparseAcc1 = (sparseGroup1 + oldVd(63, 32))(31, 0)
  private val sparseResult = Cat(0.U((dataWidth - 64).W),
    Mux(isSparseVdotAcc, sparseAcc1, sparseGroup1),
    Mux(isSparseVdotAcc, sparseAcc0, sparseGroup0))''')

p = nm/'src/isa/riscv64/instr/rvv/decode.h'
s = read(p)
anchor = '  def_INSTR_TAB("111010 1 ????? ????? ??? ????? ????? ??", vdot);'
if s.count(anchor) != 1:
    raise SystemExit('Cannot locate unique NEMU sparse decode entry')
pos = s.index(anchor)
headers = list(re.finditer(r'def_THelper\((\w+)\)', s[:pos]))
if not headers or headers[-1][1] != 'vopivv':
    raise SystemExit('Sparse entry not in expected NEMU vopivv decode table')
block = s[headers[-1].start():pos] + s[pos:s.find('}',pos)]
for m in re.finditer(r'def_INSTR_TAB\("([01? ]+)"\s*,\s*(\w+)\)', block):
    pattern = m[1].replace(' ', '')
    if overlaps(candidate, pattern):
        raise SystemExit(f'NEMU encoding overlaps {m[2]}')
replace(p, anchor, anchor+'\n  def_INSTR_TAB("111011 1 ????? ????? ??? ????? ????? ??", vdot);')

p = nm/'src/isa/riscv64/instr/rvv/vcompute.h'
replace(p, '  if (((s->isa.instr.val >> 25) & 0x7fU) == 0x75U) {',
        '''  const uint32_t sparse_encoding = (s->isa.instr.val >> 25) & 0x7fU;
  if (sparse_encoding == 0x75U || sparse_encoding == 0x77U) {
    const int accumulate = sparse_encoding == 0x77U;''')
replace(p, '    uint32_t outputs[2] = {0, 0};',
        '''    uint32_t outputs[2] = {0, 0};
    if (accumulate) {
      for (int i = 0; i < 8; ++i) {
        rtlreg_t byte = 0;
        get_vreg(id_dest->reg, i, &byte, 0, 0, 1, 1);
        outputs[i / 4] |= (uint32_t)(uint8_t)byte << (8 * (i % 4));
      }
    }''')

if app.exists():
    raise SystemExit(f'Smoke test directory already exists: {app}')
changes[app/'Makefile'] = '''NAME = vdot-s24acc-smoke
SRCS = main.c
MARCH ?= rv64gcv_zba
CFLAGS += -fno-tree-vectorize -fno-tree-slp-vectorize
include $(AM_HOME)/Makefile.app
'''
changes[app/'main.c'] = r'''#include <klib.h>
#include <stdint.h>

/* Two output channels: dot0=11; dot1=162. */
static const int8_t a[16] __attribute__((aligned(16))) =
  {1,-2,3,-4,5,-6,7,-8};
static const uint8_t w[16] __attribute__((aligned(16))) =
  {2,3,(uint8_t)-4,5,6,(uint8_t)-7,8,(uint8_t)-9,0x53,0xc9};
static const uint32_t init[4] __attribute__((aligned(16))) =
  {0xfffffff8U,0x7fffffa0U,0xaaaaaaaaU,0x55555555U};
static uint32_t out[4] __attribute__((aligned(16)));
static uint32_t plain[4] __attribute__((aligned(16)));

/* vd=v8, vs1=v1, vs2=v2. Ordinary Sparse VDOT writes v9. */
#define TEST_BODY(POLICY) \
  "vsetivli zero, 8, e8, m1, " POLICY "\n" \
  "vl1re8.v v1, (%[a])\n" \
  "vl1re8.v v2, (%[w])\n" \
  "vl1re8.v v8, (%[init])\n" \
  ".word 0xee208457\n" \
  ".word 0xee208457\n" \
  "vs1r.v v8, (%[out])\n" \
  ".word 0xea2084d7\n" \
  "vs1r.v v9, (%[plain])\n"
#define OPERANDS : [a] "r"(a), [w] "r"(w), [init] "r"(init), \
                   [out] "r"(out), [plain] "r"(plain) : "memory"

static int check(const char *name) {
  const uint32_t expected[4] = {14U,0x800000e4U,0,0};
  const uint32_t dot[4] = {11U,162U,0,0};
  for (int i = 0; i < 4; ++i) {
    if (out[i] != expected[i] || plain[i] != dot[i]) {
      printf("S24ACC FAIL %s lane=%d got=%x expected=%x plain=%x expected_plain=%x\n",
             name,i,out[i],expected[i],plain[i],dot[i]);
      return 1;
    }
  }
  printf("S24ACC PASS %s dependent chain, wrap, independent lanes, original sparse\n",name);
  return 0;
}
int main(void) {
  asm volatile("lui t0, 0x2\n" "addiw t0, t0, 512\n" "csrs mstatus, t0\n"
               "csrwi vcsr, 0\n" "csrwi vstart, 0\n" ::: "t0", "memory");
  asm volatile(TEST_BODY("tu, mu") : OPERANDS);
  if (check("tu,mu")) return 1;
  asm volatile(TEST_BODY("ta, ma") : OPERANDS);
  if (check("ta,ma")) return 1;
  printf("S24ACC SMOKE ALL PASS\n");
  return 0;
}
'''

for p in changes:
    print(f'{"PATCH" if p.exists() else "CREATE"}: {p.relative_to(root)}')
if not args.apply:
    print('DRY RUN PASS: no files changed. Re-run with --apply to write.')
else:
    # Preserve exact pre-experiment files for rollback without resetting Git.
    restore = root/'backups/stage4-s24acc-before'
    if restore.exists():
        raise SystemExit(f'Rollback directory already exists: {restore}')
    for p in changes:
        if p.exists():
            dest = restore/p.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(p.read_bytes())
    for p, s in changes.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(s)
    print(f'APPLY PASS. Rollback source files: {restore}')
    print('NOT BUILT OR VERIFIED: check oldVd dependency and run smoke with rebuilt RTL/NEMU.')
