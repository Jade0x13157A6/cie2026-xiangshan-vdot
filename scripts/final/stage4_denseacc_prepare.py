#!/usr/bin/env python3
"""Add experimental dense VDOTACC to the verified S24ACC design. Dry run by default."""
import argparse, re, shutil, hashlib, datetime
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot'); p.add_argument('--apply',action='store_true'); a=p.parse_args()
root=a.root.resolve(); xs=root/'xs-env/XiangShan'; nm=root/'xs-env/NEMU'; app=root/'xs-env/nexus-am/apps/vdot-acc-smoke'
changes={}
def read(p): return changes[p] if p in changes else p.read_text()
def rep(p,old,new):
    s=read(p)
    if s.count(old)!=1: raise SystemExit(f'Expected one anchor in {p}, got {s.count(old)}: {old!r}')
    changes[p]=s.replace(old,new,1)
def after(p,pat,new):
    s=read(p); m=list(re.finditer(pat,s,re.M))
    if len(m)!=1: raise SystemExit(f'Expected one anchor in {p}, got {len(m)}: {pat}')
    i=m[0].end(); changes[p]=s[:i]+'\n'+new+s[i:]
def overlap(x,y): return len(x)==len(y) and all(a==b or '?' in (a,b) for a,b in zip(x,y))
if app.exists(): raise SystemExit(f'Refusing overwrite: {app}')
# Check actual local decoder tables, not only reserved status in a spec.
inst=xs/'rocket-chip/src/main/scala/rocket/Instructions.scala'
dec=nm/'src/isa/riscv64/instr/rvv/decode.h'
anchor='  def_INSTR_TAB("111011 1 ????? ????? ??? ????? ????? ??", vdot);'
s=read(dec)
if s.count(anchor)!=1: raise SystemExit('Verified S24ACC NEMU decode anchor missing')
pos=s.index(anchor); headers=list(re.finditer(r'def_THelper\((\w+)\)',s[:pos]))
if not headers or headers[-1][1]!='vopivv': raise SystemExit('Unexpected NEMU decode table')
end=s.find('return EXEC_ID_inv;',pos)
if end<0: raise SystemExit('Cannot locate end of NEMU vopivv table')
block=s[headers[-1].start():end]
scala_patterns=[(m[1],m[2]) for m in re.finditer(r'\b(?:def|val)\s+(\w+)\s*=\s*BitPat\s*\(\s*"b([01?]+)"',read(inst))]
nemu_patterns=[(m[2],m[1].replace(' ','')) for m in re.finditer(r'def_INSTR_TAB\("([01? ]+)"\s*,\s*(\w+)\)',block)]
if not scala_patterns or not nemu_patterns: raise SystemExit('No patterns found')
# Prefer 110010. Other local free OPIVV encodings considered only if necessary.
for f in (0b110010,0b110011,0b110100,0b110110,0b110111):
    bits=f'{f:06b}1'+'?'*10+'000'+'?'*5+'1010111'
    conflicts=[n for n,pat in scala_patterns+nemu_patterns if overlap(bits,pat)]
    if not conflicts: break
    print(f'Skip funct6={f:06b}: {conflicts}')
else: raise SystemExit('No collision-free candidate in scanned local tables')
enc=(f<<1)|1
print(f'Dense ACC candidate: funct6={f:06b}, vm=1, funct3=000, internal opcode=59')
after(inst,r'^[ \t]*def VDOT_S24_ACC_VV\s*=.*$',f'  def VDOT_ACC_VV = BitPat("b{bits}")')
q=xs/'yunsuan/src/main/scala/yunsuan/encoding/Opcode/VialuOpcode.scala'
if re.search(r'=\s*59\.U\b',read(q)): raise SystemExit('VialuOpcode 59 already used')
after(q,r'^[ \t]*def vdots24acc\s*=\s*58\.U\(width\.W\)[ \t]*$', '  def vdotacc = 59.U(width.W)')
q=xs/'yunsuan/src/main/scala/yunsuan/package.scala'
after(q,r'^[ \t]*def vdots24acc_vv\s*=.*$', '    def vdotacc_vv = LiteralCat(FMT.VVV, SINT, VialuOpcode.vdotacc) // dense INT32 accumulation')
q=xs/'src/main/scala/xiangshan/backend/decode/VecDecoder.scala'
after(q,r'^[ \t]*VDOT_S24_ACC_VV\s*->.*$', '    VDOT_ACC_VV -> OPIVV(FuType.vialuF, VialuFixType.vdotacc_vv, T, F, F),')
q=xs/'src/main/scala/xiangshan/backend/decode/DecodeUnit.scala'
rep(q,'(VDOT_S24_ACC_VV === inst.ALL)','(VDOT_S24_ACC_VV === inst.ALL) || (VDOT_ACC_VV === inst.ALL)')
q=xs/'src/main/scala/xiangshan/backend/fu/wrapper/VIAluFix.scala'
rep(q,'  private val isVdot = fuOpType === VialuFixType.vdot_vv', '''  private val isDenseVdotAcc = fuOpType === VialuFixType.vdotacc_vv
  private val isVdot = (fuOpType === VialuFixType.vdot_vv) || isDenseVdotAcc''')
rep(q,'  private val vdotResult = Cat(0.U((dataWidth - 32).W), vdotSum32.asUInt)\n','')
rep(q,'  private val sparseAcc0 = (sparseGroup0 + oldVd(31, 0))(31, 0)', '''  // Share the low-lane accumulator between dense and sparse modes.
  private val accDot0 = Mux(isDenseVdotAcc, vdotSum32.asUInt, sparseGroup0)
  private val sparseAcc0 = (accDot0 + oldVd(31, 0))(31, 0)
  private val vdotResult = Cat(0.U((dataWidth - 32).W),
    Mux(isDenseVdotAcc, sparseAcc0, vdotSum32.asUInt))''')
rep(q,'  private val outIsVdot = RegEnable(isVdot, io.in.valid)', '''  private val outIsVdot = RegEnable(isVdot, io.in.valid)
  private val outIsDenseVdotAcc = RegEnable(isDenseVdotAcc, io.in.valid)''')
rep(q,'  private val sparseIllegal = outIsSparseVdot && (','''  private val denseAccIllegal = outIsDenseVdotAcc && (
    outVecCtrl.vsew =/= VSew.e8 || outVecCtrl.vlmul =/= 0.U ||
    outVl =/= 8.U || outVstart =/= 0.U
  )
  private val sparseIllegal = outIsSparseVdot && (''')
rep(q,'((mgu.io.out.illegal || vdotIllegal) && !outVstartGeVl) || sparseIllegal','((mgu.io.out.illegal || vdotIllegal) && !outVstartGeVl) || sparseIllegal || denseAccIllegal')
rep(dec,anchor,anchor+f'\n  def_INSTR_TAB("{f:06b} 1 ????? ????? ??? ????? ????? ??", vdot);')
q=nm/'src/isa/riscv64/instr/rvv/vcompute.h'
rep(q,'def_EHelper(vdot) {','''def_EHelper(vdot) {
  /* Dense ACC is an experimental, fixed-shape, unmasked dot8 + old vd. */
  if (((s->isa.instr.val >> 25) & 0x7fU) == ENC_PLACEHOLDER) {
    if (s->src_vmode != SRC_VV || s->vm != 1 ||
        vtype->vsew != 0 || vtype->vlmul != 0 ||
        vl->val != 8 || vstart->val != 0) longjmp_exception(EX_II);
    uint32_t acc = 0;
    for (int i = 0; i < 4; ++i) {
      rtlreg_t byte = 0;
      get_vreg(id_dest->reg, i, &byte, 0, 0, 1, 1);
      acc |= (uint32_t)(uint8_t)byte << (8 * i);
    }
    /* Read all sources before any write, including register overlap. */
    for (int i = 0; i < 8; ++i) {
      rtlreg_t x = 0, y = 0;
      get_vreg(id_src1->reg, i, &x, 0, 0, 1, 1);
      get_vreg(id_src2->reg, i, &y, 0, 0, 1, 1);
      acc += (uint32_t)((int32_t)(int8_t)(uint8_t)x * (int32_t)(int8_t)(uint8_t)y);
    }
    for (int i = 0; i < 16; ++i) {
      rtlreg_t byte = 0;
      if (i < 4) byte = (acc >> (8 * i)) & 0xffU;
      set_vreg(id_dest->reg, i, byte, 0, 0, 1);
    }
    rtl_li(s, s0, 0);
    vcsr_write(IDXVSTART, s0);
    vp_set_dirty();
    return;
  }'''.replace('ENC_PLACEHOLDER',f'0x{enc:02x}U'))
def word(vd,vs1=1,vs2=2): return f'0x{(enc<<25)|(vs2<<20)|(vs1<<15)|(vd<<7)|0x57:08x}'
print('Dense ACC vd=v8, vs1=v1, vs2=v2:',word(8))
changes[app/'Makefile']='''NAME = vdot-acc-smoke
SRCS = main.c
MARCH ?= rv64gcv_zba
CFLAGS += -fno-tree-vectorize -fno-tree-slp-vectorize
include $(AM_HOME)/Makefile.app
'''
c=r'''#include <klib.h>
#include <stdint.h>
static int8_t a[16] __attribute__((aligned(16)));
static int8_t b[16] __attribute__((aligned(16)));
static uint32_t seed[4] __attribute__((aligned(16)));
static uint32_t out[4] __attribute__((aligned(16)));
static uint32_t plain[4] __attribute__((aligned(16)));
static uint32_t rng=0x31415926U;
static uint32_t next(void) { rng^=rng<<13; rng^=rng>>17; rng^=rng<<5; return rng; }
#define LOAD(POLICY) \
  "vsetivli zero, 8, e8, m1, " POLICY "\n" \
  "vl1re8.v v1, (%[a])\n" "vl1re8.v v2, (%[b])\n"
#define CHAIN(POLICY) LOAD(POLICY) \
  "vl1re8.v v8, (%[seed])\n" \
  ".word WORD8\n" ".word WORD8\n" \
  "vs1r.v v8, (%[out])\n" ".word 0xe62084d7\n" \
  "vs1r.v v9, (%[plain])\n"
#define ARGS : : [a] "r"(a), [b] "r"(b), [seed] "r"(seed), [out] "r"(out), [plain] "r"(plain) : "memory"
static int check(uint32_t exp) {
  return out[0]!=exp || out[1] || out[2] || out[3];
}
static uint32_t lo32(const int8_t *p) {
  uint32_t v=0; for(int i=0;i<4;++i) v|=(uint32_t)(uint8_t)p[i]<<(8*i); return v;
}
int main(void) {
  asm volatile("lui t0, 0x2\n" "addiw t0,t0,512\n" "csrs mstatus,t0\n" "csrwi vcsr,0\n" "csrwi vstart,0\n" ::: "t0", "memory");
  for(int n=0;n<64;++n) {
    for(int i=0;i<16;++i) { a[i]=(int8_t)(uint8_t)next(); b[i]=(int8_t)(uint8_t)next(); }
    if(n<2) for(int i=0;i<8;++i) { a[i]=-128; b[i]=n?127:-128; }
    seed[0]=n==0?0xfffffff0U:n==1?0x80000010U:next();
    seed[1]=next(); seed[2]=next(); seed[3]=next();
    int32_t dot=0; for(int i=0;i<8;++i) dot+=(int32_t)a[i]*b[i];
    uint32_t exp=seed[0]+2U*(uint32_t)dot;
    asm volatile(CHAIN("tu, mu") ARGS);
    if(check(exp) || plain[0]!=(uint32_t)dot || plain[1] || plain[2] || plain[3]) { printf("DENSEACC FAIL tu case=%d\n",n); return 1; }
    asm volatile(CHAIN("ta, ma") ARGS);
    if(check(exp) || plain[0]!=(uint32_t)dot || plain[1] || plain[2] || plain[3]) { printf("DENSEACC FAIL ta case=%d\n",n); return 1; }
    asm volatile(LOAD("ta, ma") ".word WORD1\n" "vs1r.v v1, (%[out])\n" ARGS);
    if(check(lo32(a)+(uint32_t)dot)) { printf("DENSEACC FAIL overlap vs1 case=%d\n",n); return 1; }
    asm volatile(LOAD("ta, ma") ".word WORD2\n" "vs1r.v v2, (%[out])\n" ARGS);
    if(check(lo32(b)+(uint32_t)dot)) { printf("DENSEACC FAIL overlap vs2 case=%d\n",n); return 1; }
  }
  printf("DENSEACC ALL PASS cases=64 policies=2 overlap=2 chain=yes wrap=yes original_dense=yes\n");
  return 0;
}
'''
for d in (8,1,2): c=c.replace(f'WORD{d}',word(d))
changes[app/'main.c']=c
changes[app/'encoding.txt']=f'funct6={f:06b}\nvm=1\nfunct3=000\nvd8_vs1_v1_vs2_v2={word(8)}\n'
for q in changes: print(('PATCH' if q.exists() else 'CREATE')+': '+str(q.relative_to(root)))
if not a.apply:
    print('DRY RUN PASS: no files changed'); raise SystemExit(0)
# Snapshot the verified S24ACC sources and binaries before touching the tree.
bak=root/'backups'/('stage4-denseacc-before-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
bak.mkdir(parents=True,exist_ok=False)
for q in changes:
    if q.exists():
        dst=bak/q.relative_to(root); dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(q,dst)
for q in (xs/'build/emu',nm/'build/riscv64-nemu-interpreter-so'):
    dst=bak/q.name; shutil.copy2(q,dst)
(bak/'simulator.sha256').write_text(''.join(f'{hashlib.sha256((bak/n).read_bytes()).hexdigest()}  {n}\n' for n in ('emu','riscv64-nemu-interpreter-so')))
for q,s in changes.items(): q.parent.mkdir(parents=True,exist_ok=True); q.write_text(s)
print('APPLY PASS:',bak)
print('NOT BUILT OR VERIFIED')
