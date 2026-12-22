"""Generate deltas only from the public-pair snapshot, and apply them once."""
import os,re,json,difflib,hashlib,subprocess as sp
from pathlib import Path
w=Path(os.environ['R7']).resolve()
ref=json.loads(Path('round5/public-pair.json').read_text())
out=Path('round7/patches').resolve()
delta={}
scala=[]
def change(path,*edits):
    p=w/path
    assert hashlib.sha256(p.read_bytes()).hexdigest()==ref[('' if path.startswith('NEMU/') else 'XiangShan/')+path]
    root,name=path.split('/',1)
    if root=='src':root,name='xs',path
    old=s=p.read_text()
    for a,b in edits:
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    delta.setdefault(root,[]).extend(difflib.unified_diff(old.splitlines(True),s.splitlines(True),'a/'+name,'b/'+name))
    if path.endswith('.scala'):scala.append(path)
    return s
def before(key,line):return key,line+'\n'+key
r=change('rocket-chip/src/main/scala/rocket/Instructions.scala',before('  def VDOT2_ACC_VV =','  def VDOT16_VV = BitPat("b1101001??????????000?????1010111")'))
patterns=re.findall(r'^\s*def\s+(\w+)\s*=\s*BitPat\("b([01?]{32})"\)',r,re.M)
for vm in '10':
    p='110100'+vm+'?'*10+'000?????1010111'
    hits=[n for n,b in patterns if all(i==j or '?' in (i,j) for i,j in zip(p,b))]
    print('Rocket',len(patterns),vm,hits)
    assert len(patterns)>=848 and hits==(['VDOT16_VV'] if vm=='1' else [])
y='yunsuan/src/main/scala/yunsuan/'
codes=change(y+'encoding/Opcode/VialuOpcode.scala',before('  def vdot2acc =','  def vdot16 = 61.U(width.W)'))
assert codes.count('61.U(')==1
change(y+'package.scala',before('    def vdot2acc_vv =','    def vdot16_vv = LiteralCat(FMT.VVV, SINT, VialuOpcode.vdot16)'))
b='src/main/scala/xiangshan/backend/'
change(b+'decode/VecDecoder.scala',before('    VDOT2_ACC_VV ->','    VDOT16_VV -> OPIVV(FuType.vialuF, VialuFixType.vdot16_vv, T, F, F),'))
change(b+'fu/wrapper/CSR.scala',('(VDOT_VV === faultWord)','(VDOT16_VV === faultWord) || (VDOT_VV === faultWord)'))
change(b+'fu/wrapper/VIAluFix.scala',
 before('  private val isPair =','  private val isFull = fuOpType === VialuFixType.vdot16_vv'),
 ('private val isVdot = (','private val isVdot = isFull || ('),
 ('val accDot0 = Mux(isDenseVdotAcc,','val accDot0 = Mux(isDenseVdotAcc || isFull,'),
 ('  private val sparseAcc0 = (accDot0 + oldVd(31, 0))(31, 0)\n',''),
 ('outside pair mode','outside pair/full modes'),
 ('upperWeights = Mux(isPair,','upperWeights = Mux(isPair || isFull,'),
 ('val a = vs1(8*i+7, 8*i).asSInt','val a = Mux(isFull, vs1(8*i+71, 8*i+64), vs1(8*i+7, 8*i)).asSInt'),
 before('  private val sparseAcc1 =','  // Extend each dot8 before addition: 16 * (-128)^2 exceeds signed 19 bits.\n  private val sparseAcc0 = (accDot0 + Mux(isFull, pairHi, oldVd(31, 0)))(31, 0)'),
 ('Mux(isDenseVdotAcc, sparseAcc0','Mux(isDenseVdotAcc || isFull, sparseAcc0'),
 before('  private val outIsVdot =','  private val outIsFull = RegEnable(isFull, io.in.valid)'),
 ('val vdotIllegal = outIsVdot && (','val vdotIllegal = outIsVdot && (\n    (outIsFull && (outVl =/= 16.U || outVstart =/= 0.U)) ||'))
n='NEMU/src/isa/riscv64/instr/rvv/'
dec=change(n+'decode.h',before('  def_INSTR_TAB("110011 1 ????? ????? ??? ????? ????? ??", vdot);','  def_INSTR_TAB("110100 1 ????? ????? ??? ????? ????? ??", vdot);'))
tbl=dec.split('def_THelper(vopivv) {')[1].split('def_THelper(vopivx)')[0]
for vm in '10':
    matches=[p for p in re.findall(r'def_INSTR_TAB\("([01? ]+)"',tbl) if all(i==j or i=='?' for i,j in zip(p.replace(' ',''),'110100'+vm))]
    print('NEMU vopivv',vm,matches)
    assert len(matches)==int(vm)
change(n+'vcompute.h',before('  /* Two signed dot8 products', '''  /* VDOT16.VV uses all bytes of both sources, including when vd aliases. */
  if ((s->isa.instr.val & 0xfe00707fU) == 0xd2000057U) {
    if (s->src_vmode != SRC_VV || s->vm != 1 ||
        vtype->vsew != 0 || vtype->vlmul != 0 ||
        vl->val != 16 || vstart->val != 0) longjmp_exception(EX_II);
    int32_t sum = 0;
    for (int j = 0; j < 16; ++j) {
      rtlreg_t x = 0, w = 0;
      get_vreg(id_src1->reg, j, &x, 0, 0, 1, 1);
      get_vreg(id_src2->reg, j, &w, 0, 0, 1, 1);
      sum += (int32_t)(int8_t)(uint8_t)x * (int32_t)(int8_t)(uint8_t)w;
    }
    for (int j = 0; j < 16; ++j) {
      rtlreg_t byte = j < 4 ? ((uint32_t)sum >> (8*j)) & 255U : 0;
      set_vreg(id_dest->reg, j, byte, 0, 0, 1);
    }
    rtl_li(s, s0, 0);
    vcsr_write(IDXVSTART, s0);
    vp_set_dirty();
    return;
  }'''))
for root,lines in delta.items():
    patch=out/(root+'.patch')
    if patch.exists():assert patch.read_text()==''.join(lines)
    else:patch.write_text(''.join(lines))
    for arg in (['--check'],[]):
        sp.run(['git','apply',*arg,str(patch)],cwd=w if root=='xs' else w/root,check=True)
(w/'scala.list').write_text('\n'.join(scala))
print('PASS patch checks',len(scala),'Scala + 2 C headers')
