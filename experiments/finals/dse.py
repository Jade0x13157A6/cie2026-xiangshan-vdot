"""Reuse the frozen four-way Nangate flow in a scratch tree, substitute two candidates."""
import sys,tempfile,shutil
from pathlib import Path
sys.path.insert(0,'../../scripts/final')
import stage4_csa_hybrid as flow
root=Path(tempfile.mkdtemp(prefix='dse.',dir=Path('../../..').resolve()))
(root/'vdot_ppa_study').symlink_to(Path('../../../vdot_ppa_study').resolve())
src=Path('../../results/stage4/csa-hybrid')
out=root/'cie2026-jade-vdot/results/stage4/csa-hybrid'
out.mkdir(parents=True)
print(root,flush=True)
def generate(_,dst):
    assert dst==out
    for top in ['csa_current','csa_hybrid_shared']:
        shutil.copy(src/(top+'.sv'),out)
    base=(src/'csa_hybrid_shared.sv').read_text()
    for top,isolated in [('merged',False),('isolate',True)]:
        code=base.split('wire [31:0] acc0=')[0].replace('csa_hybrid_shared',top)
        code+="""
// One low carry-propagate result for all modes. Gate both accumulator operands.
wire [31:0] low=add3(l,mode[1] ? 32'b0 : h,mode[0] ? oldvd[31:0] : 32'b0);
wire [31:0] high=h+(mode[0] ? oldvd[63:32] : 32'b0);
assign result={mode[1] ? high : 32'b0,low};
endmodule
"""
        if isolated:
            code=code.replace('high=h+(mode[0]',"high=(mode[1] ? h : 32'b0)+((mode==3)")
        (out/(top+'.sv')).write_text(code)
    tb=(src/'tb.sv').read_text().replace('csa_fused','merged').replace('csa_hybrid_split','isolate')
    (out/'tb.sv').write_text(tb)
# Preserve mapping, STA constraints, reference testbench and mode cases.
generate(src,out)
flow.run_comparison(root,out,['csa_current','merged','csa_hybrid_shared','isolate'],jobs=1)
