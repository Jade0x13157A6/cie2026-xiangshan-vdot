"""Build the isolated OPIVV pair-accumulate reference. Existing cases remain intact."""
from pathlib import Path
import tempfile,subprocess as sp,os,difflib,sys
ws=Path('../../..').resolve()
d=Path(tempfile.mkdtemp(dir=ws,prefix='r3ref.'))
print(d,flush=True)
sp.run(['rsync','-a','--exclude=.git','--exclude=/build',str(ws/'xs-env/NEMU')+'/',str(d)],check=True)
patch=[]
def insert(name,key,new):
    p=d/'src/isa/riscv64/instr/rvv'/name
    s=p.read_text()
    assert s.count(key)==1
    t=s.replace(key,new+key)
    patch.extend(difflib.unified_diff(s.splitlines(True),t.splitlines(True),'a/'+str(p.relative_to(d)),'b/'+str(p.relative_to(d))))
    p.write_text(t)
insert('decode.h','  def_INSTR_TAB("110010 1 ????? ????? ??? ????? ????? ??", vdot);',
       '  def_INSTR_TAB("110011 1 ????? ????? ??? ????? ????? ??", vdot);\n')
insert('vcompute.h','  /* Dense ACC is',r'''  /* Two signed dot8 products share vs1. Read all three sources before vd. */
  if ((s->isa.instr.val & 0xfe00707fU) == 0xce000057U) {
    if (s->src_vmode != SRC_VV || s->vm != 1 ||
        vtype->vsew != 0 || vtype->vlmul != 0 ||
        vl->val != 8 || vstart->val != 0) longjmp_exception(EX_II);
    uint32_t pair[2] = {0,0};
    for (int j = 0; j < 8; ++j) {
      rtlreg_t x = 0, old = 0;
      get_vreg(id_dest->reg, j, &old, 0, 0, 1, 1);
      pair[j/4] += (uint32_t)(uint8_t)old << (8*(j%4));
      get_vreg(id_src1->reg, j, &x, 0, 0, 1, 1);
      for (int r = 0; r < 2; ++r) {
        rtlreg_t w = 0;
        get_vreg(id_src2->reg, 8*r+j, &w, 0, 0, 1, 1);
        pair[r] += (uint32_t)((int32_t)(int8_t)(uint8_t)x * (int32_t)(int8_t)(uint8_t)w);
      }
    }
    for (int j = 0; j < 16; ++j) {
      rtlreg_t byte = j < 8 ? (pair[j/4] >> (8*(j%4))) & 255U : 0;
      set_vreg(id_dest->reg, j, byte, 0, 0, 1);
    }
    rtl_li(s, s0, 0);
    vcsr_write(IDXVSTART, s0);
    vp_set_dirty();
    return;
  }
''')
(d/'pair-nemu.patch').write_text(''.join(patch))
os.environ['NEMU_HOME']=str(d)
sp.run(['gcc','--version'],check=True)
sp.run(['nice','-n','10','make','__NOT_DEFINED=1','-j2'],cwd=d,check=True)
sp.run(['sha256sum',str(d/'build/riscv64-nemu-interpreter-so')],check=True)
