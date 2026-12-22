"""Extract verbatim registered VDOT cone and ILLEGAL output, pinned to the audited build."""
from pathlib import Path
import hashlib
f=Path('../../../xs-env/XiangShan/build/rtl/VIAluFix.sv').read_bytes()
assert hashlib.sha256(f).hexdigest()=='46dd4c6174e4c7d0ef2ca034f18ff969869cdb17c7b4e1d07d7d9c3cab444d94'
def lines(a,b):
    print(*f.decode().splitlines()[a-1:b],sep='\n')
print("""module cone(input clock, input [8:0] io_in_bits_ctrl_fuOpType,
 input [63:0] io_in_bits_data_src_0,io_in_bits_data_src_2,
 input [79:0] io_in_bits_data_src_1,
 input [7:0] io_in_bits_dataPipe_1_src_4,io_in_bits_ctrlPipe_1_vpu_vstart,
 input [1:0] io_in_bits_ctrlPipe_1_vpu_vsew,
 input [2:0] io_in_bits_ctrlPipe_1_vpu_vlmul,
 output io_out_bits_ctrl_exceptionVec_2,output [127:0] result);
 wire io_in_valid=1;""")
lines(268,273)
lines(580,582)
lines(589,756)
print('end end')
lines(1097,1104)
print('assign result=outIsSparseVdot ? outSparseResult : outVdotResult; endmodule')
