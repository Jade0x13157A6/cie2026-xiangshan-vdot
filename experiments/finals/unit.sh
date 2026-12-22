#!/bin/bash
set -eu
b=$(mktemp -d)
echo "$b"
sed '/^ wire io_in_valid=1;/q' <(python3 extract.py) > "$b/cone.sv"
cat >> "$b/cone.sv" <<'SV'
VIAluFix dut(.clock,.reset(1'b0),.io_in_valid,.io_in_bits_ctrl_fuOpType,
 .io_in_bits_data_src_0({64'b0,io_in_bits_data_src_0}),
 .io_in_bits_data_src_1({48'b0,io_in_bits_data_src_1}),
 .io_in_bits_data_src_2({64'b0,io_in_bits_data_src_2}),
 .io_in_bits_dataPipe_1_src_4,.io_in_bits_ctrlPipe_1_vpu_vstart,
 .io_in_bits_ctrlPipe_1_vpu_vsew,.io_in_bits_ctrlPipe_1_vpu_vlmul,
 .io_out_bits_ctrl_exceptionVec_2,.io_out_bits_res_data(result));
endmodule
SV
sha256sum "$1"
verilator --cc --exe --build -j 1 -DSYNTHESIS --top cone -Wno-PINMISSING -Wno-fatal --Mdir "$b/obj" "$b/cone.sv" "$1" "$PWD/check.cpp"
"$b/obj/Vcone" 256 corner
"$b/obj/Vcone" 100000 corner
