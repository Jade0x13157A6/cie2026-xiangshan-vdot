`timescale 1ns/1ps
module tb;
reg reset;
reg clock;
reg io_flush_valid;
reg io_flush_bits_isRVC;
reg io_flush_bits_robIdx_flag;
reg [7:0] io_flush_bits_robIdx_value;
reg io_flush_bits_ftqIdx_flag;
reg [5:0] io_flush_bits_ftqIdx_value;
reg [3:0] io_flush_bits_ftqOffset;
reg io_flush_bits_level;
reg io_flush_bits_interrupt;
reg [49:0] io_flush_bits_cfiUpdate_pc;
reg io_flush_bits_cfiUpdate_pd_valid;
reg io_flush_bits_cfiUpdate_pd_isRVC;
reg [1:0] io_flush_bits_cfiUpdate_pd_brType;
reg io_flush_bits_cfiUpdate_pd_isCall;
reg io_flush_bits_cfiUpdate_pd_isRet;
reg [3:0] io_flush_bits_cfiUpdate_ssp;
reg [2:0] io_flush_bits_cfiUpdate_sctr;
reg io_flush_bits_cfiUpdate_TOSW_flag;
reg [4:0] io_flush_bits_cfiUpdate_TOSW_value;
reg io_flush_bits_cfiUpdate_TOSR_flag;
reg [4:0] io_flush_bits_cfiUpdate_TOSR_value;
reg io_flush_bits_cfiUpdate_NOS_flag;
reg [4:0] io_flush_bits_cfiUpdate_NOS_value;
reg [49:0] io_flush_bits_cfiUpdate_topAddr;
reg [10:0] io_flush_bits_cfiUpdate_folded_hist_hist_17_folded_hist;
reg [10:0] io_flush_bits_cfiUpdate_folded_hist_hist_16_folded_hist;
reg [6:0] io_flush_bits_cfiUpdate_folded_hist_hist_15_folded_hist;
reg [7:0] io_flush_bits_cfiUpdate_folded_hist_hist_14_folded_hist;
reg [8:0] io_flush_bits_cfiUpdate_folded_hist_hist_13_folded_hist;
reg [3:0] io_flush_bits_cfiUpdate_folded_hist_hist_12_folded_hist;
reg [7:0] io_flush_bits_cfiUpdate_folded_hist_hist_11_folded_hist;
reg [8:0] io_flush_bits_cfiUpdate_folded_hist_hist_10_folded_hist;
reg [6:0] io_flush_bits_cfiUpdate_folded_hist_hist_9_folded_hist;
reg [7:0] io_flush_bits_cfiUpdate_folded_hist_hist_8_folded_hist;
reg [6:0] io_flush_bits_cfiUpdate_folded_hist_hist_7_folded_hist;
reg [8:0] io_flush_bits_cfiUpdate_folded_hist_hist_6_folded_hist;
reg [6:0] io_flush_bits_cfiUpdate_folded_hist_hist_5_folded_hist;
reg [7:0] io_flush_bits_cfiUpdate_folded_hist_hist_4_folded_hist;
reg [7:0] io_flush_bits_cfiUpdate_folded_hist_hist_3_folded_hist;
reg [7:0] io_flush_bits_cfiUpdate_folded_hist_hist_2_folded_hist;
reg [10:0] io_flush_bits_cfiUpdate_folded_hist_hist_1_folded_hist;
reg [7:0] io_flush_bits_cfiUpdate_folded_hist_hist_0_folded_hist;
reg io_flush_bits_cfiUpdate_afhob_afhob_5_bits_0;
reg io_flush_bits_cfiUpdate_afhob_afhob_5_bits_1;
reg io_flush_bits_cfiUpdate_afhob_afhob_5_bits_2;
reg io_flush_bits_cfiUpdate_afhob_afhob_5_bits_3;
reg io_flush_bits_cfiUpdate_afhob_afhob_4_bits_0;
reg io_flush_bits_cfiUpdate_afhob_afhob_4_bits_1;
reg io_flush_bits_cfiUpdate_afhob_afhob_4_bits_2;
reg io_flush_bits_cfiUpdate_afhob_afhob_4_bits_3;
reg io_flush_bits_cfiUpdate_afhob_afhob_3_bits_0;
reg io_flush_bits_cfiUpdate_afhob_afhob_3_bits_1;
reg io_flush_bits_cfiUpdate_afhob_afhob_3_bits_2;
reg io_flush_bits_cfiUpdate_afhob_afhob_3_bits_3;
reg io_flush_bits_cfiUpdate_afhob_afhob_2_bits_0;
reg io_flush_bits_cfiUpdate_afhob_afhob_2_bits_1;
reg io_flush_bits_cfiUpdate_afhob_afhob_2_bits_2;
reg io_flush_bits_cfiUpdate_afhob_afhob_2_bits_3;
reg io_flush_bits_cfiUpdate_afhob_afhob_1_bits_0;
reg io_flush_bits_cfiUpdate_afhob_afhob_1_bits_1;
reg io_flush_bits_cfiUpdate_afhob_afhob_1_bits_2;
reg io_flush_bits_cfiUpdate_afhob_afhob_1_bits_3;
reg io_flush_bits_cfiUpdate_afhob_afhob_0_bits_0;
reg io_flush_bits_cfiUpdate_afhob_afhob_0_bits_1;
reg io_flush_bits_cfiUpdate_afhob_afhob_0_bits_2;
reg io_flush_bits_cfiUpdate_afhob_afhob_0_bits_3;
reg [2:0] io_flush_bits_cfiUpdate_lastBrNumOH;
reg [3:0] io_flush_bits_cfiUpdate_ghr;
reg io_flush_bits_cfiUpdate_histPtr_flag;
reg [7:0] io_flush_bits_cfiUpdate_histPtr_value;
reg [9:0] io_flush_bits_cfiUpdate_specCnt_0;
reg [9:0] io_flush_bits_cfiUpdate_specCnt_1;
reg io_flush_bits_cfiUpdate_br_hit;
reg io_flush_bits_cfiUpdate_jr_hit;
reg io_flush_bits_cfiUpdate_sc_hit;
reg io_flush_bits_cfiUpdate_predTaken;
reg [49:0] io_flush_bits_cfiUpdate_target;
reg io_flush_bits_cfiUpdate_taken;
reg io_flush_bits_cfiUpdate_isMisPred;
reg [1:0] io_flush_bits_cfiUpdate_shift;
reg io_flush_bits_cfiUpdate_addIntoHist;
reg io_flush_bits_cfiUpdate_backendIGPF;
reg io_flush_bits_cfiUpdate_backendIPF;
reg io_flush_bits_cfiUpdate_backendIAF;
reg [63:0] io_flush_bits_fullTarget;
reg io_flush_bits_stFtqIdx_flag;
reg [5:0] io_flush_bits_stFtqIdx_value;
reg [3:0] io_flush_bits_stFtqOffset;
reg [63:0] io_flush_bits_debug_runahead_checkpoint_id;
reg io_flush_bits_debugIsCtrl;
reg io_flush_bits_debugIsMemVio;
reg io_in_valid;
reg [8:0] io_in_bits_ctrl_fuOpType;
reg io_in_bits_ctrl_robIdx_flag;
reg [7:0] io_in_bits_ctrl_robIdx_value;
reg [7:0] io_in_bits_ctrl_pdest;
reg io_in_bits_ctrl_vecWen;
reg io_in_bits_ctrl_v0Wen;
reg io_in_bits_ctrl_vpu_vill;
reg io_in_bits_ctrl_vpu_vma;
reg io_in_bits_ctrl_vpu_vta;
reg [1:0] io_in_bits_ctrl_vpu_vsew;
reg [2:0] io_in_bits_ctrl_vpu_vlmul;
reg io_in_bits_ctrl_vpu_specVill;
reg io_in_bits_ctrl_vpu_specVma;
reg io_in_bits_ctrl_vpu_specVta;
reg [1:0] io_in_bits_ctrl_vpu_specVsew;
reg [2:0] io_in_bits_ctrl_vpu_specVlmul;
reg io_in_bits_ctrl_vpu_vm;
reg [7:0] io_in_bits_ctrl_vpu_vstart;
reg [2:0] io_in_bits_ctrl_vpu_frm;
reg io_in_bits_ctrl_vpu_fpu_isFpToVecInst;
reg io_in_bits_ctrl_vpu_fpu_isFP32Instr;
reg io_in_bits_ctrl_vpu_fpu_isFP64Instr;
reg io_in_bits_ctrl_vpu_fpu_isReduction;
reg io_in_bits_ctrl_vpu_fpu_isFoldTo1_2;
reg io_in_bits_ctrl_vpu_fpu_isFoldTo1_4;
reg io_in_bits_ctrl_vpu_fpu_isFoldTo1_8;
reg [1:0] io_in_bits_ctrl_vpu_vxrm;
reg [6:0] io_in_bits_ctrl_vpu_vuopIdx;
reg io_in_bits_ctrl_vpu_lastUop;
reg [127:0] io_in_bits_ctrl_vpu_vmask;
reg [7:0] io_in_bits_ctrl_vpu_vl;
reg [2:0] io_in_bits_ctrl_vpu_nf;
reg [1:0] io_in_bits_ctrl_vpu_veew;
reg io_in_bits_ctrl_vpu_isReverse;
reg io_in_bits_ctrl_vpu_isExt;
reg io_in_bits_ctrl_vpu_isNarrow;
reg io_in_bits_ctrl_vpu_isDstMask;
reg io_in_bits_ctrl_vpu_isOpMask;
reg io_in_bits_ctrl_vpu_isMove;
reg io_in_bits_ctrl_vpu_isDependOldVd;
reg io_in_bits_ctrl_vpu_isWritePartVd;
reg io_in_bits_ctrl_vpu_isVleff;
reg [8:0] io_in_bits_ctrlPipe_0_fuOpType;
reg io_in_bits_ctrlPipe_0_robIdx_flag;
reg [7:0] io_in_bits_ctrlPipe_0_robIdx_value;
reg [7:0] io_in_bits_ctrlPipe_0_pdest;
reg io_in_bits_ctrlPipe_0_vecWen;
reg io_in_bits_ctrlPipe_0_v0Wen;
reg io_in_bits_ctrlPipe_0_vpu_vill;
reg io_in_bits_ctrlPipe_0_vpu_vma;
reg io_in_bits_ctrlPipe_0_vpu_vta;
reg [1:0] io_in_bits_ctrlPipe_0_vpu_vsew;
reg [2:0] io_in_bits_ctrlPipe_0_vpu_vlmul;
reg io_in_bits_ctrlPipe_0_vpu_specVill;
reg io_in_bits_ctrlPipe_0_vpu_specVma;
reg io_in_bits_ctrlPipe_0_vpu_specVta;
reg [1:0] io_in_bits_ctrlPipe_0_vpu_specVsew;
reg [2:0] io_in_bits_ctrlPipe_0_vpu_specVlmul;
reg io_in_bits_ctrlPipe_0_vpu_vm;
reg [7:0] io_in_bits_ctrlPipe_0_vpu_vstart;
reg [2:0] io_in_bits_ctrlPipe_0_vpu_frm;
reg io_in_bits_ctrlPipe_0_vpu_fpu_isFpToVecInst;
reg io_in_bits_ctrlPipe_0_vpu_fpu_isFP32Instr;
reg io_in_bits_ctrlPipe_0_vpu_fpu_isFP64Instr;
reg io_in_bits_ctrlPipe_0_vpu_fpu_isReduction;
reg io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_2;
reg io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_4;
reg io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_8;
reg [1:0] io_in_bits_ctrlPipe_0_vpu_vxrm;
reg [6:0] io_in_bits_ctrlPipe_0_vpu_vuopIdx;
reg io_in_bits_ctrlPipe_0_vpu_lastUop;
reg [127:0] io_in_bits_ctrlPipe_0_vpu_vmask;
reg [7:0] io_in_bits_ctrlPipe_0_vpu_vl;
reg [2:0] io_in_bits_ctrlPipe_0_vpu_nf;
reg [1:0] io_in_bits_ctrlPipe_0_vpu_veew;
reg io_in_bits_ctrlPipe_0_vpu_isReverse;
reg io_in_bits_ctrlPipe_0_vpu_isExt;
reg io_in_bits_ctrlPipe_0_vpu_isNarrow;
reg io_in_bits_ctrlPipe_0_vpu_isDstMask;
reg io_in_bits_ctrlPipe_0_vpu_isOpMask;
reg io_in_bits_ctrlPipe_0_vpu_isMove;
reg io_in_bits_ctrlPipe_0_vpu_isDependOldVd;
reg io_in_bits_ctrlPipe_0_vpu_isWritePartVd;
reg io_in_bits_ctrlPipe_0_vpu_isVleff;
reg [8:0] io_in_bits_ctrlPipe_1_fuOpType;
reg io_in_bits_ctrlPipe_1_robIdx_flag;
reg [7:0] io_in_bits_ctrlPipe_1_robIdx_value;
reg [7:0] io_in_bits_ctrlPipe_1_pdest;
reg io_in_bits_ctrlPipe_1_vecWen;
reg io_in_bits_ctrlPipe_1_v0Wen;
reg io_in_bits_ctrlPipe_1_vpu_vill;
reg io_in_bits_ctrlPipe_1_vpu_vma;
reg io_in_bits_ctrlPipe_1_vpu_vta;
reg [1:0] io_in_bits_ctrlPipe_1_vpu_vsew;
reg [2:0] io_in_bits_ctrlPipe_1_vpu_vlmul;
reg io_in_bits_ctrlPipe_1_vpu_specVill;
reg io_in_bits_ctrlPipe_1_vpu_specVma;
reg io_in_bits_ctrlPipe_1_vpu_specVta;
reg [1:0] io_in_bits_ctrlPipe_1_vpu_specVsew;
reg [2:0] io_in_bits_ctrlPipe_1_vpu_specVlmul;
reg io_in_bits_ctrlPipe_1_vpu_vm;
reg [7:0] io_in_bits_ctrlPipe_1_vpu_vstart;
reg [2:0] io_in_bits_ctrlPipe_1_vpu_frm;
reg io_in_bits_ctrlPipe_1_vpu_fpu_isFpToVecInst;
reg io_in_bits_ctrlPipe_1_vpu_fpu_isFP32Instr;
reg io_in_bits_ctrlPipe_1_vpu_fpu_isFP64Instr;
reg io_in_bits_ctrlPipe_1_vpu_fpu_isReduction;
reg io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_2;
reg io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_4;
reg io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_8;
reg [1:0] io_in_bits_ctrlPipe_1_vpu_vxrm;
reg [6:0] io_in_bits_ctrlPipe_1_vpu_vuopIdx;
reg io_in_bits_ctrlPipe_1_vpu_lastUop;
reg [127:0] io_in_bits_ctrlPipe_1_vpu_vmask;
reg [7:0] io_in_bits_ctrlPipe_1_vpu_vl;
reg [2:0] io_in_bits_ctrlPipe_1_vpu_nf;
reg [1:0] io_in_bits_ctrlPipe_1_vpu_veew;
reg io_in_bits_ctrlPipe_1_vpu_isReverse;
reg io_in_bits_ctrlPipe_1_vpu_isExt;
reg io_in_bits_ctrlPipe_1_vpu_isNarrow;
reg io_in_bits_ctrlPipe_1_vpu_isDstMask;
reg io_in_bits_ctrlPipe_1_vpu_isOpMask;
reg io_in_bits_ctrlPipe_1_vpu_isMove;
reg io_in_bits_ctrlPipe_1_vpu_isDependOldVd;
reg io_in_bits_ctrlPipe_1_vpu_isWritePartVd;
reg io_in_bits_ctrlPipe_1_vpu_isVleff;
reg io_in_bits_validPipe_0;
reg io_in_bits_validPipe_1;
reg [7:0] io_in_bits_data_src_4;
reg [127:0] io_in_bits_data_src_3;
reg [127:0] io_in_bits_data_src_2;
reg [127:0] io_in_bits_data_src_1;
reg [127:0] io_in_bits_data_src_0;
reg [127:0] io_in_bits_data_imm;
reg [7:0] io_in_bits_dataPipe_0_src_4;
reg [127:0] io_in_bits_dataPipe_0_src_3;
reg [127:0] io_in_bits_dataPipe_0_src_2;
reg [127:0] io_in_bits_dataPipe_0_src_1;
reg [127:0] io_in_bits_dataPipe_0_src_0;
reg [127:0] io_in_bits_dataPipe_0_imm;
reg [7:0] io_in_bits_dataPipe_1_src_4;
reg [127:0] io_in_bits_dataPipe_1_src_3;
reg [127:0] io_in_bits_dataPipe_1_src_2;
reg [127:0] io_in_bits_dataPipe_1_src_1;
reg [127:0] io_in_bits_dataPipe_1_src_0;
reg [127:0] io_in_bits_dataPipe_1_imm;
reg io_in_bits_perfDebugInfo_eliminatedMove;
reg [63:0] io_in_bits_perfDebugInfo_renameTime;
reg [63:0] io_in_bits_perfDebugInfo_dispatchTime;
reg [63:0] io_in_bits_perfDebugInfo_enqRsTime;
reg [63:0] io_in_bits_perfDebugInfo_selectTime;
reg [63:0] io_in_bits_perfDebugInfo_issueTime;
reg [63:0] io_in_bits_perfDebugInfo_writebackTime;
reg [63:0] io_in_bits_perfDebugInfo_runahead_checkpoint_id;
reg [63:0] io_in_bits_perfDebugInfo_tlbFirstReqTime;
reg [63:0] io_in_bits_perfDebugInfo_tlbRespTime;
reg io_out_ready;
reg [1:0] io_vxrm;
wire io_in_ready;
wire io_out_valid;
wire io_out_bits_ctrl_robIdx_flag;
wire [7:0] io_out_bits_ctrl_robIdx_value;
wire [7:0] io_out_bits_ctrl_pdest;
wire io_out_bits_ctrl_vecWen;
wire io_out_bits_ctrl_v0Wen;
wire io_out_bits_ctrl_exceptionVec_0;
wire io_out_bits_ctrl_exceptionVec_1;
wire io_out_bits_ctrl_exceptionVec_2;
wire io_out_bits_ctrl_exceptionVec_3;
wire io_out_bits_ctrl_exceptionVec_4;
wire io_out_bits_ctrl_exceptionVec_5;
wire io_out_bits_ctrl_exceptionVec_6;
wire io_out_bits_ctrl_exceptionVec_7;
wire io_out_bits_ctrl_exceptionVec_8;
wire io_out_bits_ctrl_exceptionVec_9;
wire io_out_bits_ctrl_exceptionVec_10;
wire io_out_bits_ctrl_exceptionVec_11;
wire io_out_bits_ctrl_exceptionVec_12;
wire io_out_bits_ctrl_exceptionVec_13;
wire io_out_bits_ctrl_exceptionVec_14;
wire io_out_bits_ctrl_exceptionVec_15;
wire io_out_bits_ctrl_exceptionVec_16;
wire io_out_bits_ctrl_exceptionVec_17;
wire io_out_bits_ctrl_exceptionVec_18;
wire io_out_bits_ctrl_exceptionVec_19;
wire io_out_bits_ctrl_exceptionVec_20;
wire io_out_bits_ctrl_exceptionVec_21;
wire io_out_bits_ctrl_exceptionVec_22;
wire io_out_bits_ctrl_exceptionVec_23;
wire io_out_bits_ctrl_vpu_vill;
wire io_out_bits_ctrl_vpu_vma;
wire io_out_bits_ctrl_vpu_vta;
wire [1:0] io_out_bits_ctrl_vpu_vsew;
wire [2:0] io_out_bits_ctrl_vpu_vlmul;
wire io_out_bits_ctrl_vpu_specVill;
wire io_out_bits_ctrl_vpu_specVma;
wire io_out_bits_ctrl_vpu_specVta;
wire [1:0] io_out_bits_ctrl_vpu_specVsew;
wire [2:0] io_out_bits_ctrl_vpu_specVlmul;
wire io_out_bits_ctrl_vpu_vm;
wire [7:0] io_out_bits_ctrl_vpu_vstart;
wire [2:0] io_out_bits_ctrl_vpu_frm;
wire io_out_bits_ctrl_vpu_fpu_isFpToVecInst;
wire io_out_bits_ctrl_vpu_fpu_isFP32Instr;
wire io_out_bits_ctrl_vpu_fpu_isFP64Instr;
wire io_out_bits_ctrl_vpu_fpu_isReduction;
wire io_out_bits_ctrl_vpu_fpu_isFoldTo1_2;
wire io_out_bits_ctrl_vpu_fpu_isFoldTo1_4;
wire io_out_bits_ctrl_vpu_fpu_isFoldTo1_8;
wire [1:0] io_out_bits_ctrl_vpu_vxrm;
wire [6:0] io_out_bits_ctrl_vpu_vuopIdx;
wire io_out_bits_ctrl_vpu_lastUop;
wire [127:0] io_out_bits_ctrl_vpu_vmask;
wire [7:0] io_out_bits_ctrl_vpu_vl;
wire [2:0] io_out_bits_ctrl_vpu_nf;
wire [1:0] io_out_bits_ctrl_vpu_veew;
wire io_out_bits_ctrl_vpu_isReverse;
wire io_out_bits_ctrl_vpu_isExt;
wire io_out_bits_ctrl_vpu_isNarrow;
wire io_out_bits_ctrl_vpu_isDstMask;
wire io_out_bits_ctrl_vpu_isOpMask;
wire io_out_bits_ctrl_vpu_isMove;
wire io_out_bits_ctrl_vpu_isDependOldVd;
wire io_out_bits_ctrl_vpu_isWritePartVd;
wire io_out_bits_ctrl_vpu_isVleff;
wire [127:0] io_out_bits_res_data;
wire io_out_bits_res_vxsat;
wire io_out_bits_perfDebugInfo_eliminatedMove;
wire [63:0] io_out_bits_perfDebugInfo_renameTime;
wire [63:0] io_out_bits_perfDebugInfo_dispatchTime;
wire [63:0] io_out_bits_perfDebugInfo_enqRsTime;
wire [63:0] io_out_bits_perfDebugInfo_selectTime;
wire [63:0] io_out_bits_perfDebugInfo_issueTime;
wire [63:0] io_out_bits_perfDebugInfo_writebackTime;
wire [63:0] io_out_bits_perfDebugInfo_runahead_checkpoint_id;
wire [63:0] io_out_bits_perfDebugInfo_tlbFirstReqTime;
wire [63:0] io_out_bits_perfDebugInfo_tlbRespTime;
VIAluFix dut (
  .reset(reset),
  .clock(clock),
  .io_flush_valid(io_flush_valid),
  .io_flush_bits_isRVC(io_flush_bits_isRVC),
  .io_flush_bits_robIdx_flag(io_flush_bits_robIdx_flag),
  .io_flush_bits_robIdx_value(io_flush_bits_robIdx_value),
  .io_flush_bits_ftqIdx_flag(io_flush_bits_ftqIdx_flag),
  .io_flush_bits_ftqIdx_value(io_flush_bits_ftqIdx_value),
  .io_flush_bits_ftqOffset(io_flush_bits_ftqOffset),
  .io_flush_bits_level(io_flush_bits_level),
  .io_flush_bits_interrupt(io_flush_bits_interrupt),
  .io_flush_bits_cfiUpdate_pc(io_flush_bits_cfiUpdate_pc),
  .io_flush_bits_cfiUpdate_pd_valid(io_flush_bits_cfiUpdate_pd_valid),
  .io_flush_bits_cfiUpdate_pd_isRVC(io_flush_bits_cfiUpdate_pd_isRVC),
  .io_flush_bits_cfiUpdate_pd_brType(io_flush_bits_cfiUpdate_pd_brType),
  .io_flush_bits_cfiUpdate_pd_isCall(io_flush_bits_cfiUpdate_pd_isCall),
  .io_flush_bits_cfiUpdate_pd_isRet(io_flush_bits_cfiUpdate_pd_isRet),
  .io_flush_bits_cfiUpdate_ssp(io_flush_bits_cfiUpdate_ssp),
  .io_flush_bits_cfiUpdate_sctr(io_flush_bits_cfiUpdate_sctr),
  .io_flush_bits_cfiUpdate_TOSW_flag(io_flush_bits_cfiUpdate_TOSW_flag),
  .io_flush_bits_cfiUpdate_TOSW_value(io_flush_bits_cfiUpdate_TOSW_value),
  .io_flush_bits_cfiUpdate_TOSR_flag(io_flush_bits_cfiUpdate_TOSR_flag),
  .io_flush_bits_cfiUpdate_TOSR_value(io_flush_bits_cfiUpdate_TOSR_value),
  .io_flush_bits_cfiUpdate_NOS_flag(io_flush_bits_cfiUpdate_NOS_flag),
  .io_flush_bits_cfiUpdate_NOS_value(io_flush_bits_cfiUpdate_NOS_value),
  .io_flush_bits_cfiUpdate_topAddr(io_flush_bits_cfiUpdate_topAddr),
  .io_flush_bits_cfiUpdate_folded_hist_hist_17_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_17_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_16_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_16_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_15_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_15_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_14_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_14_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_13_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_13_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_12_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_12_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_11_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_11_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_10_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_10_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_9_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_9_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_8_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_8_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_7_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_7_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_6_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_6_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_5_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_5_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_4_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_4_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_3_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_3_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_2_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_2_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_1_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_1_folded_hist),
  .io_flush_bits_cfiUpdate_folded_hist_hist_0_folded_hist(io_flush_bits_cfiUpdate_folded_hist_hist_0_folded_hist),
  .io_flush_bits_cfiUpdate_afhob_afhob_5_bits_0(io_flush_bits_cfiUpdate_afhob_afhob_5_bits_0),
  .io_flush_bits_cfiUpdate_afhob_afhob_5_bits_1(io_flush_bits_cfiUpdate_afhob_afhob_5_bits_1),
  .io_flush_bits_cfiUpdate_afhob_afhob_5_bits_2(io_flush_bits_cfiUpdate_afhob_afhob_5_bits_2),
  .io_flush_bits_cfiUpdate_afhob_afhob_5_bits_3(io_flush_bits_cfiUpdate_afhob_afhob_5_bits_3),
  .io_flush_bits_cfiUpdate_afhob_afhob_4_bits_0(io_flush_bits_cfiUpdate_afhob_afhob_4_bits_0),
  .io_flush_bits_cfiUpdate_afhob_afhob_4_bits_1(io_flush_bits_cfiUpdate_afhob_afhob_4_bits_1),
  .io_flush_bits_cfiUpdate_afhob_afhob_4_bits_2(io_flush_bits_cfiUpdate_afhob_afhob_4_bits_2),
  .io_flush_bits_cfiUpdate_afhob_afhob_4_bits_3(io_flush_bits_cfiUpdate_afhob_afhob_4_bits_3),
  .io_flush_bits_cfiUpdate_afhob_afhob_3_bits_0(io_flush_bits_cfiUpdate_afhob_afhob_3_bits_0),
  .io_flush_bits_cfiUpdate_afhob_afhob_3_bits_1(io_flush_bits_cfiUpdate_afhob_afhob_3_bits_1),
  .io_flush_bits_cfiUpdate_afhob_afhob_3_bits_2(io_flush_bits_cfiUpdate_afhob_afhob_3_bits_2),
  .io_flush_bits_cfiUpdate_afhob_afhob_3_bits_3(io_flush_bits_cfiUpdate_afhob_afhob_3_bits_3),
  .io_flush_bits_cfiUpdate_afhob_afhob_2_bits_0(io_flush_bits_cfiUpdate_afhob_afhob_2_bits_0),
  .io_flush_bits_cfiUpdate_afhob_afhob_2_bits_1(io_flush_bits_cfiUpdate_afhob_afhob_2_bits_1),
  .io_flush_bits_cfiUpdate_afhob_afhob_2_bits_2(io_flush_bits_cfiUpdate_afhob_afhob_2_bits_2),
  .io_flush_bits_cfiUpdate_afhob_afhob_2_bits_3(io_flush_bits_cfiUpdate_afhob_afhob_2_bits_3),
  .io_flush_bits_cfiUpdate_afhob_afhob_1_bits_0(io_flush_bits_cfiUpdate_afhob_afhob_1_bits_0),
  .io_flush_bits_cfiUpdate_afhob_afhob_1_bits_1(io_flush_bits_cfiUpdate_afhob_afhob_1_bits_1),
  .io_flush_bits_cfiUpdate_afhob_afhob_1_bits_2(io_flush_bits_cfiUpdate_afhob_afhob_1_bits_2),
  .io_flush_bits_cfiUpdate_afhob_afhob_1_bits_3(io_flush_bits_cfiUpdate_afhob_afhob_1_bits_3),
  .io_flush_bits_cfiUpdate_afhob_afhob_0_bits_0(io_flush_bits_cfiUpdate_afhob_afhob_0_bits_0),
  .io_flush_bits_cfiUpdate_afhob_afhob_0_bits_1(io_flush_bits_cfiUpdate_afhob_afhob_0_bits_1),
  .io_flush_bits_cfiUpdate_afhob_afhob_0_bits_2(io_flush_bits_cfiUpdate_afhob_afhob_0_bits_2),
  .io_flush_bits_cfiUpdate_afhob_afhob_0_bits_3(io_flush_bits_cfiUpdate_afhob_afhob_0_bits_3),
  .io_flush_bits_cfiUpdate_lastBrNumOH(io_flush_bits_cfiUpdate_lastBrNumOH),
  .io_flush_bits_cfiUpdate_ghr(io_flush_bits_cfiUpdate_ghr),
  .io_flush_bits_cfiUpdate_histPtr_flag(io_flush_bits_cfiUpdate_histPtr_flag),
  .io_flush_bits_cfiUpdate_histPtr_value(io_flush_bits_cfiUpdate_histPtr_value),
  .io_flush_bits_cfiUpdate_specCnt_0(io_flush_bits_cfiUpdate_specCnt_0),
  .io_flush_bits_cfiUpdate_specCnt_1(io_flush_bits_cfiUpdate_specCnt_1),
  .io_flush_bits_cfiUpdate_br_hit(io_flush_bits_cfiUpdate_br_hit),
  .io_flush_bits_cfiUpdate_jr_hit(io_flush_bits_cfiUpdate_jr_hit),
  .io_flush_bits_cfiUpdate_sc_hit(io_flush_bits_cfiUpdate_sc_hit),
  .io_flush_bits_cfiUpdate_predTaken(io_flush_bits_cfiUpdate_predTaken),
  .io_flush_bits_cfiUpdate_target(io_flush_bits_cfiUpdate_target),
  .io_flush_bits_cfiUpdate_taken(io_flush_bits_cfiUpdate_taken),
  .io_flush_bits_cfiUpdate_isMisPred(io_flush_bits_cfiUpdate_isMisPred),
  .io_flush_bits_cfiUpdate_shift(io_flush_bits_cfiUpdate_shift),
  .io_flush_bits_cfiUpdate_addIntoHist(io_flush_bits_cfiUpdate_addIntoHist),
  .io_flush_bits_cfiUpdate_backendIGPF(io_flush_bits_cfiUpdate_backendIGPF),
  .io_flush_bits_cfiUpdate_backendIPF(io_flush_bits_cfiUpdate_backendIPF),
  .io_flush_bits_cfiUpdate_backendIAF(io_flush_bits_cfiUpdate_backendIAF),
  .io_flush_bits_fullTarget(io_flush_bits_fullTarget),
  .io_flush_bits_stFtqIdx_flag(io_flush_bits_stFtqIdx_flag),
  .io_flush_bits_stFtqIdx_value(io_flush_bits_stFtqIdx_value),
  .io_flush_bits_stFtqOffset(io_flush_bits_stFtqOffset),
  .io_flush_bits_debug_runahead_checkpoint_id(io_flush_bits_debug_runahead_checkpoint_id),
  .io_flush_bits_debugIsCtrl(io_flush_bits_debugIsCtrl),
  .io_flush_bits_debugIsMemVio(io_flush_bits_debugIsMemVio),
  .io_in_ready(io_in_ready),
  .io_in_valid(io_in_valid),
  .io_in_bits_ctrl_fuOpType(io_in_bits_ctrl_fuOpType),
  .io_in_bits_ctrl_robIdx_flag(io_in_bits_ctrl_robIdx_flag),
  .io_in_bits_ctrl_robIdx_value(io_in_bits_ctrl_robIdx_value),
  .io_in_bits_ctrl_pdest(io_in_bits_ctrl_pdest),
  .io_in_bits_ctrl_vecWen(io_in_bits_ctrl_vecWen),
  .io_in_bits_ctrl_v0Wen(io_in_bits_ctrl_v0Wen),
  .io_in_bits_ctrl_vpu_vill(io_in_bits_ctrl_vpu_vill),
  .io_in_bits_ctrl_vpu_vma(io_in_bits_ctrl_vpu_vma),
  .io_in_bits_ctrl_vpu_vta(io_in_bits_ctrl_vpu_vta),
  .io_in_bits_ctrl_vpu_vsew(io_in_bits_ctrl_vpu_vsew),
  .io_in_bits_ctrl_vpu_vlmul(io_in_bits_ctrl_vpu_vlmul),
  .io_in_bits_ctrl_vpu_specVill(io_in_bits_ctrl_vpu_specVill),
  .io_in_bits_ctrl_vpu_specVma(io_in_bits_ctrl_vpu_specVma),
  .io_in_bits_ctrl_vpu_specVta(io_in_bits_ctrl_vpu_specVta),
  .io_in_bits_ctrl_vpu_specVsew(io_in_bits_ctrl_vpu_specVsew),
  .io_in_bits_ctrl_vpu_specVlmul(io_in_bits_ctrl_vpu_specVlmul),
  .io_in_bits_ctrl_vpu_vm(io_in_bits_ctrl_vpu_vm),
  .io_in_bits_ctrl_vpu_vstart(io_in_bits_ctrl_vpu_vstart),
  .io_in_bits_ctrl_vpu_frm(io_in_bits_ctrl_vpu_frm),
  .io_in_bits_ctrl_vpu_fpu_isFpToVecInst(io_in_bits_ctrl_vpu_fpu_isFpToVecInst),
  .io_in_bits_ctrl_vpu_fpu_isFP32Instr(io_in_bits_ctrl_vpu_fpu_isFP32Instr),
  .io_in_bits_ctrl_vpu_fpu_isFP64Instr(io_in_bits_ctrl_vpu_fpu_isFP64Instr),
  .io_in_bits_ctrl_vpu_fpu_isReduction(io_in_bits_ctrl_vpu_fpu_isReduction),
  .io_in_bits_ctrl_vpu_fpu_isFoldTo1_2(io_in_bits_ctrl_vpu_fpu_isFoldTo1_2),
  .io_in_bits_ctrl_vpu_fpu_isFoldTo1_4(io_in_bits_ctrl_vpu_fpu_isFoldTo1_4),
  .io_in_bits_ctrl_vpu_fpu_isFoldTo1_8(io_in_bits_ctrl_vpu_fpu_isFoldTo1_8),
  .io_in_bits_ctrl_vpu_vxrm(io_in_bits_ctrl_vpu_vxrm),
  .io_in_bits_ctrl_vpu_vuopIdx(io_in_bits_ctrl_vpu_vuopIdx),
  .io_in_bits_ctrl_vpu_lastUop(io_in_bits_ctrl_vpu_lastUop),
  .io_in_bits_ctrl_vpu_vmask(io_in_bits_ctrl_vpu_vmask),
  .io_in_bits_ctrl_vpu_vl(io_in_bits_ctrl_vpu_vl),
  .io_in_bits_ctrl_vpu_nf(io_in_bits_ctrl_vpu_nf),
  .io_in_bits_ctrl_vpu_veew(io_in_bits_ctrl_vpu_veew),
  .io_in_bits_ctrl_vpu_isReverse(io_in_bits_ctrl_vpu_isReverse),
  .io_in_bits_ctrl_vpu_isExt(io_in_bits_ctrl_vpu_isExt),
  .io_in_bits_ctrl_vpu_isNarrow(io_in_bits_ctrl_vpu_isNarrow),
  .io_in_bits_ctrl_vpu_isDstMask(io_in_bits_ctrl_vpu_isDstMask),
  .io_in_bits_ctrl_vpu_isOpMask(io_in_bits_ctrl_vpu_isOpMask),
  .io_in_bits_ctrl_vpu_isMove(io_in_bits_ctrl_vpu_isMove),
  .io_in_bits_ctrl_vpu_isDependOldVd(io_in_bits_ctrl_vpu_isDependOldVd),
  .io_in_bits_ctrl_vpu_isWritePartVd(io_in_bits_ctrl_vpu_isWritePartVd),
  .io_in_bits_ctrl_vpu_isVleff(io_in_bits_ctrl_vpu_isVleff),
  .io_in_bits_ctrlPipe_0_fuOpType(io_in_bits_ctrlPipe_0_fuOpType),
  .io_in_bits_ctrlPipe_0_robIdx_flag(io_in_bits_ctrlPipe_0_robIdx_flag),
  .io_in_bits_ctrlPipe_0_robIdx_value(io_in_bits_ctrlPipe_0_robIdx_value),
  .io_in_bits_ctrlPipe_0_pdest(io_in_bits_ctrlPipe_0_pdest),
  .io_in_bits_ctrlPipe_0_vecWen(io_in_bits_ctrlPipe_0_vecWen),
  .io_in_bits_ctrlPipe_0_v0Wen(io_in_bits_ctrlPipe_0_v0Wen),
  .io_in_bits_ctrlPipe_0_vpu_vill(io_in_bits_ctrlPipe_0_vpu_vill),
  .io_in_bits_ctrlPipe_0_vpu_vma(io_in_bits_ctrlPipe_0_vpu_vma),
  .io_in_bits_ctrlPipe_0_vpu_vta(io_in_bits_ctrlPipe_0_vpu_vta),
  .io_in_bits_ctrlPipe_0_vpu_vsew(io_in_bits_ctrlPipe_0_vpu_vsew),
  .io_in_bits_ctrlPipe_0_vpu_vlmul(io_in_bits_ctrlPipe_0_vpu_vlmul),
  .io_in_bits_ctrlPipe_0_vpu_specVill(io_in_bits_ctrlPipe_0_vpu_specVill),
  .io_in_bits_ctrlPipe_0_vpu_specVma(io_in_bits_ctrlPipe_0_vpu_specVma),
  .io_in_bits_ctrlPipe_0_vpu_specVta(io_in_bits_ctrlPipe_0_vpu_specVta),
  .io_in_bits_ctrlPipe_0_vpu_specVsew(io_in_bits_ctrlPipe_0_vpu_specVsew),
  .io_in_bits_ctrlPipe_0_vpu_specVlmul(io_in_bits_ctrlPipe_0_vpu_specVlmul),
  .io_in_bits_ctrlPipe_0_vpu_vm(io_in_bits_ctrlPipe_0_vpu_vm),
  .io_in_bits_ctrlPipe_0_vpu_vstart(io_in_bits_ctrlPipe_0_vpu_vstart),
  .io_in_bits_ctrlPipe_0_vpu_frm(io_in_bits_ctrlPipe_0_vpu_frm),
  .io_in_bits_ctrlPipe_0_vpu_fpu_isFpToVecInst(io_in_bits_ctrlPipe_0_vpu_fpu_isFpToVecInst),
  .io_in_bits_ctrlPipe_0_vpu_fpu_isFP32Instr(io_in_bits_ctrlPipe_0_vpu_fpu_isFP32Instr),
  .io_in_bits_ctrlPipe_0_vpu_fpu_isFP64Instr(io_in_bits_ctrlPipe_0_vpu_fpu_isFP64Instr),
  .io_in_bits_ctrlPipe_0_vpu_fpu_isReduction(io_in_bits_ctrlPipe_0_vpu_fpu_isReduction),
  .io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_2(io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_2),
  .io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_4(io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_4),
  .io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_8(io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_8),
  .io_in_bits_ctrlPipe_0_vpu_vxrm(io_in_bits_ctrlPipe_0_vpu_vxrm),
  .io_in_bits_ctrlPipe_0_vpu_vuopIdx(io_in_bits_ctrlPipe_0_vpu_vuopIdx),
  .io_in_bits_ctrlPipe_0_vpu_lastUop(io_in_bits_ctrlPipe_0_vpu_lastUop),
  .io_in_bits_ctrlPipe_0_vpu_vmask(io_in_bits_ctrlPipe_0_vpu_vmask),
  .io_in_bits_ctrlPipe_0_vpu_vl(io_in_bits_ctrlPipe_0_vpu_vl),
  .io_in_bits_ctrlPipe_0_vpu_nf(io_in_bits_ctrlPipe_0_vpu_nf),
  .io_in_bits_ctrlPipe_0_vpu_veew(io_in_bits_ctrlPipe_0_vpu_veew),
  .io_in_bits_ctrlPipe_0_vpu_isReverse(io_in_bits_ctrlPipe_0_vpu_isReverse),
  .io_in_bits_ctrlPipe_0_vpu_isExt(io_in_bits_ctrlPipe_0_vpu_isExt),
  .io_in_bits_ctrlPipe_0_vpu_isNarrow(io_in_bits_ctrlPipe_0_vpu_isNarrow),
  .io_in_bits_ctrlPipe_0_vpu_isDstMask(io_in_bits_ctrlPipe_0_vpu_isDstMask),
  .io_in_bits_ctrlPipe_0_vpu_isOpMask(io_in_bits_ctrlPipe_0_vpu_isOpMask),
  .io_in_bits_ctrlPipe_0_vpu_isMove(io_in_bits_ctrlPipe_0_vpu_isMove),
  .io_in_bits_ctrlPipe_0_vpu_isDependOldVd(io_in_bits_ctrlPipe_0_vpu_isDependOldVd),
  .io_in_bits_ctrlPipe_0_vpu_isWritePartVd(io_in_bits_ctrlPipe_0_vpu_isWritePartVd),
  .io_in_bits_ctrlPipe_0_vpu_isVleff(io_in_bits_ctrlPipe_0_vpu_isVleff),
  .io_in_bits_ctrlPipe_1_fuOpType(io_in_bits_ctrlPipe_1_fuOpType),
  .io_in_bits_ctrlPipe_1_robIdx_flag(io_in_bits_ctrlPipe_1_robIdx_flag),
  .io_in_bits_ctrlPipe_1_robIdx_value(io_in_bits_ctrlPipe_1_robIdx_value),
  .io_in_bits_ctrlPipe_1_pdest(io_in_bits_ctrlPipe_1_pdest),
  .io_in_bits_ctrlPipe_1_vecWen(io_in_bits_ctrlPipe_1_vecWen),
  .io_in_bits_ctrlPipe_1_v0Wen(io_in_bits_ctrlPipe_1_v0Wen),
  .io_in_bits_ctrlPipe_1_vpu_vill(io_in_bits_ctrlPipe_1_vpu_vill),
  .io_in_bits_ctrlPipe_1_vpu_vma(io_in_bits_ctrlPipe_1_vpu_vma),
  .io_in_bits_ctrlPipe_1_vpu_vta(io_in_bits_ctrlPipe_1_vpu_vta),
  .io_in_bits_ctrlPipe_1_vpu_vsew(io_in_bits_ctrlPipe_1_vpu_vsew),
  .io_in_bits_ctrlPipe_1_vpu_vlmul(io_in_bits_ctrlPipe_1_vpu_vlmul),
  .io_in_bits_ctrlPipe_1_vpu_specVill(io_in_bits_ctrlPipe_1_vpu_specVill),
  .io_in_bits_ctrlPipe_1_vpu_specVma(io_in_bits_ctrlPipe_1_vpu_specVma),
  .io_in_bits_ctrlPipe_1_vpu_specVta(io_in_bits_ctrlPipe_1_vpu_specVta),
  .io_in_bits_ctrlPipe_1_vpu_specVsew(io_in_bits_ctrlPipe_1_vpu_specVsew),
  .io_in_bits_ctrlPipe_1_vpu_specVlmul(io_in_bits_ctrlPipe_1_vpu_specVlmul),
  .io_in_bits_ctrlPipe_1_vpu_vm(io_in_bits_ctrlPipe_1_vpu_vm),
  .io_in_bits_ctrlPipe_1_vpu_vstart(io_in_bits_ctrlPipe_1_vpu_vstart),
  .io_in_bits_ctrlPipe_1_vpu_frm(io_in_bits_ctrlPipe_1_vpu_frm),
  .io_in_bits_ctrlPipe_1_vpu_fpu_isFpToVecInst(io_in_bits_ctrlPipe_1_vpu_fpu_isFpToVecInst),
  .io_in_bits_ctrlPipe_1_vpu_fpu_isFP32Instr(io_in_bits_ctrlPipe_1_vpu_fpu_isFP32Instr),
  .io_in_bits_ctrlPipe_1_vpu_fpu_isFP64Instr(io_in_bits_ctrlPipe_1_vpu_fpu_isFP64Instr),
  .io_in_bits_ctrlPipe_1_vpu_fpu_isReduction(io_in_bits_ctrlPipe_1_vpu_fpu_isReduction),
  .io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_2(io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_2),
  .io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_4(io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_4),
  .io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_8(io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_8),
  .io_in_bits_ctrlPipe_1_vpu_vxrm(io_in_bits_ctrlPipe_1_vpu_vxrm),
  .io_in_bits_ctrlPipe_1_vpu_vuopIdx(io_in_bits_ctrlPipe_1_vpu_vuopIdx),
  .io_in_bits_ctrlPipe_1_vpu_lastUop(io_in_bits_ctrlPipe_1_vpu_lastUop),
  .io_in_bits_ctrlPipe_1_vpu_vmask(io_in_bits_ctrlPipe_1_vpu_vmask),
  .io_in_bits_ctrlPipe_1_vpu_vl(io_in_bits_ctrlPipe_1_vpu_vl),
  .io_in_bits_ctrlPipe_1_vpu_nf(io_in_bits_ctrlPipe_1_vpu_nf),
  .io_in_bits_ctrlPipe_1_vpu_veew(io_in_bits_ctrlPipe_1_vpu_veew),
  .io_in_bits_ctrlPipe_1_vpu_isReverse(io_in_bits_ctrlPipe_1_vpu_isReverse),
  .io_in_bits_ctrlPipe_1_vpu_isExt(io_in_bits_ctrlPipe_1_vpu_isExt),
  .io_in_bits_ctrlPipe_1_vpu_isNarrow(io_in_bits_ctrlPipe_1_vpu_isNarrow),
  .io_in_bits_ctrlPipe_1_vpu_isDstMask(io_in_bits_ctrlPipe_1_vpu_isDstMask),
  .io_in_bits_ctrlPipe_1_vpu_isOpMask(io_in_bits_ctrlPipe_1_vpu_isOpMask),
  .io_in_bits_ctrlPipe_1_vpu_isMove(io_in_bits_ctrlPipe_1_vpu_isMove),
  .io_in_bits_ctrlPipe_1_vpu_isDependOldVd(io_in_bits_ctrlPipe_1_vpu_isDependOldVd),
  .io_in_bits_ctrlPipe_1_vpu_isWritePartVd(io_in_bits_ctrlPipe_1_vpu_isWritePartVd),
  .io_in_bits_ctrlPipe_1_vpu_isVleff(io_in_bits_ctrlPipe_1_vpu_isVleff),
  .io_in_bits_validPipe_0(io_in_bits_validPipe_0),
  .io_in_bits_validPipe_1(io_in_bits_validPipe_1),
  .io_in_bits_data_src_4(io_in_bits_data_src_4),
  .io_in_bits_data_src_3(io_in_bits_data_src_3),
  .io_in_bits_data_src_2(io_in_bits_data_src_2),
  .io_in_bits_data_src_1(io_in_bits_data_src_1),
  .io_in_bits_data_src_0(io_in_bits_data_src_0),
  .io_in_bits_data_imm(io_in_bits_data_imm),
  .io_in_bits_dataPipe_0_src_4(io_in_bits_dataPipe_0_src_4),
  .io_in_bits_dataPipe_0_src_3(io_in_bits_dataPipe_0_src_3),
  .io_in_bits_dataPipe_0_src_2(io_in_bits_dataPipe_0_src_2),
  .io_in_bits_dataPipe_0_src_1(io_in_bits_dataPipe_0_src_1),
  .io_in_bits_dataPipe_0_src_0(io_in_bits_dataPipe_0_src_0),
  .io_in_bits_dataPipe_0_imm(io_in_bits_dataPipe_0_imm),
  .io_in_bits_dataPipe_1_src_4(io_in_bits_dataPipe_1_src_4),
  .io_in_bits_dataPipe_1_src_3(io_in_bits_dataPipe_1_src_3),
  .io_in_bits_dataPipe_1_src_2(io_in_bits_dataPipe_1_src_2),
  .io_in_bits_dataPipe_1_src_1(io_in_bits_dataPipe_1_src_1),
  .io_in_bits_dataPipe_1_src_0(io_in_bits_dataPipe_1_src_0),
  .io_in_bits_dataPipe_1_imm(io_in_bits_dataPipe_1_imm),
  .io_in_bits_perfDebugInfo_eliminatedMove(io_in_bits_perfDebugInfo_eliminatedMove),
  .io_in_bits_perfDebugInfo_renameTime(io_in_bits_perfDebugInfo_renameTime),
  .io_in_bits_perfDebugInfo_dispatchTime(io_in_bits_perfDebugInfo_dispatchTime),
  .io_in_bits_perfDebugInfo_enqRsTime(io_in_bits_perfDebugInfo_enqRsTime),
  .io_in_bits_perfDebugInfo_selectTime(io_in_bits_perfDebugInfo_selectTime),
  .io_in_bits_perfDebugInfo_issueTime(io_in_bits_perfDebugInfo_issueTime),
  .io_in_bits_perfDebugInfo_writebackTime(io_in_bits_perfDebugInfo_writebackTime),
  .io_in_bits_perfDebugInfo_runahead_checkpoint_id(io_in_bits_perfDebugInfo_runahead_checkpoint_id),
  .io_in_bits_perfDebugInfo_tlbFirstReqTime(io_in_bits_perfDebugInfo_tlbFirstReqTime),
  .io_in_bits_perfDebugInfo_tlbRespTime(io_in_bits_perfDebugInfo_tlbRespTime),
  .io_out_ready(io_out_ready),
  .io_out_valid(io_out_valid),
  .io_out_bits_ctrl_robIdx_flag(io_out_bits_ctrl_robIdx_flag),
  .io_out_bits_ctrl_robIdx_value(io_out_bits_ctrl_robIdx_value),
  .io_out_bits_ctrl_pdest(io_out_bits_ctrl_pdest),
  .io_out_bits_ctrl_vecWen(io_out_bits_ctrl_vecWen),
  .io_out_bits_ctrl_v0Wen(io_out_bits_ctrl_v0Wen),
  .io_out_bits_ctrl_exceptionVec_0(io_out_bits_ctrl_exceptionVec_0),
  .io_out_bits_ctrl_exceptionVec_1(io_out_bits_ctrl_exceptionVec_1),
  .io_out_bits_ctrl_exceptionVec_2(io_out_bits_ctrl_exceptionVec_2),
  .io_out_bits_ctrl_exceptionVec_3(io_out_bits_ctrl_exceptionVec_3),
  .io_out_bits_ctrl_exceptionVec_4(io_out_bits_ctrl_exceptionVec_4),
  .io_out_bits_ctrl_exceptionVec_5(io_out_bits_ctrl_exceptionVec_5),
  .io_out_bits_ctrl_exceptionVec_6(io_out_bits_ctrl_exceptionVec_6),
  .io_out_bits_ctrl_exceptionVec_7(io_out_bits_ctrl_exceptionVec_7),
  .io_out_bits_ctrl_exceptionVec_8(io_out_bits_ctrl_exceptionVec_8),
  .io_out_bits_ctrl_exceptionVec_9(io_out_bits_ctrl_exceptionVec_9),
  .io_out_bits_ctrl_exceptionVec_10(io_out_bits_ctrl_exceptionVec_10),
  .io_out_bits_ctrl_exceptionVec_11(io_out_bits_ctrl_exceptionVec_11),
  .io_out_bits_ctrl_exceptionVec_12(io_out_bits_ctrl_exceptionVec_12),
  .io_out_bits_ctrl_exceptionVec_13(io_out_bits_ctrl_exceptionVec_13),
  .io_out_bits_ctrl_exceptionVec_14(io_out_bits_ctrl_exceptionVec_14),
  .io_out_bits_ctrl_exceptionVec_15(io_out_bits_ctrl_exceptionVec_15),
  .io_out_bits_ctrl_exceptionVec_16(io_out_bits_ctrl_exceptionVec_16),
  .io_out_bits_ctrl_exceptionVec_17(io_out_bits_ctrl_exceptionVec_17),
  .io_out_bits_ctrl_exceptionVec_18(io_out_bits_ctrl_exceptionVec_18),
  .io_out_bits_ctrl_exceptionVec_19(io_out_bits_ctrl_exceptionVec_19),
  .io_out_bits_ctrl_exceptionVec_20(io_out_bits_ctrl_exceptionVec_20),
  .io_out_bits_ctrl_exceptionVec_21(io_out_bits_ctrl_exceptionVec_21),
  .io_out_bits_ctrl_exceptionVec_22(io_out_bits_ctrl_exceptionVec_22),
  .io_out_bits_ctrl_exceptionVec_23(io_out_bits_ctrl_exceptionVec_23),
  .io_out_bits_ctrl_vpu_vill(io_out_bits_ctrl_vpu_vill),
  .io_out_bits_ctrl_vpu_vma(io_out_bits_ctrl_vpu_vma),
  .io_out_bits_ctrl_vpu_vta(io_out_bits_ctrl_vpu_vta),
  .io_out_bits_ctrl_vpu_vsew(io_out_bits_ctrl_vpu_vsew),
  .io_out_bits_ctrl_vpu_vlmul(io_out_bits_ctrl_vpu_vlmul),
  .io_out_bits_ctrl_vpu_specVill(io_out_bits_ctrl_vpu_specVill),
  .io_out_bits_ctrl_vpu_specVma(io_out_bits_ctrl_vpu_specVma),
  .io_out_bits_ctrl_vpu_specVta(io_out_bits_ctrl_vpu_specVta),
  .io_out_bits_ctrl_vpu_specVsew(io_out_bits_ctrl_vpu_specVsew),
  .io_out_bits_ctrl_vpu_specVlmul(io_out_bits_ctrl_vpu_specVlmul),
  .io_out_bits_ctrl_vpu_vm(io_out_bits_ctrl_vpu_vm),
  .io_out_bits_ctrl_vpu_vstart(io_out_bits_ctrl_vpu_vstart),
  .io_out_bits_ctrl_vpu_frm(io_out_bits_ctrl_vpu_frm),
  .io_out_bits_ctrl_vpu_fpu_isFpToVecInst(io_out_bits_ctrl_vpu_fpu_isFpToVecInst),
  .io_out_bits_ctrl_vpu_fpu_isFP32Instr(io_out_bits_ctrl_vpu_fpu_isFP32Instr),
  .io_out_bits_ctrl_vpu_fpu_isFP64Instr(io_out_bits_ctrl_vpu_fpu_isFP64Instr),
  .io_out_bits_ctrl_vpu_fpu_isReduction(io_out_bits_ctrl_vpu_fpu_isReduction),
  .io_out_bits_ctrl_vpu_fpu_isFoldTo1_2(io_out_bits_ctrl_vpu_fpu_isFoldTo1_2),
  .io_out_bits_ctrl_vpu_fpu_isFoldTo1_4(io_out_bits_ctrl_vpu_fpu_isFoldTo1_4),
  .io_out_bits_ctrl_vpu_fpu_isFoldTo1_8(io_out_bits_ctrl_vpu_fpu_isFoldTo1_8),
  .io_out_bits_ctrl_vpu_vxrm(io_out_bits_ctrl_vpu_vxrm),
  .io_out_bits_ctrl_vpu_vuopIdx(io_out_bits_ctrl_vpu_vuopIdx),
  .io_out_bits_ctrl_vpu_lastUop(io_out_bits_ctrl_vpu_lastUop),
  .io_out_bits_ctrl_vpu_vmask(io_out_bits_ctrl_vpu_vmask),
  .io_out_bits_ctrl_vpu_vl(io_out_bits_ctrl_vpu_vl),
  .io_out_bits_ctrl_vpu_nf(io_out_bits_ctrl_vpu_nf),
  .io_out_bits_ctrl_vpu_veew(io_out_bits_ctrl_vpu_veew),
  .io_out_bits_ctrl_vpu_isReverse(io_out_bits_ctrl_vpu_isReverse),
  .io_out_bits_ctrl_vpu_isExt(io_out_bits_ctrl_vpu_isExt),
  .io_out_bits_ctrl_vpu_isNarrow(io_out_bits_ctrl_vpu_isNarrow),
  .io_out_bits_ctrl_vpu_isDstMask(io_out_bits_ctrl_vpu_isDstMask),
  .io_out_bits_ctrl_vpu_isOpMask(io_out_bits_ctrl_vpu_isOpMask),
  .io_out_bits_ctrl_vpu_isMove(io_out_bits_ctrl_vpu_isMove),
  .io_out_bits_ctrl_vpu_isDependOldVd(io_out_bits_ctrl_vpu_isDependOldVd),
  .io_out_bits_ctrl_vpu_isWritePartVd(io_out_bits_ctrl_vpu_isWritePartVd),
  .io_out_bits_ctrl_vpu_isVleff(io_out_bits_ctrl_vpu_isVleff),
  .io_out_bits_res_data(io_out_bits_res_data),
  .io_out_bits_res_vxsat(io_out_bits_res_vxsat),
  .io_out_bits_perfDebugInfo_eliminatedMove(io_out_bits_perfDebugInfo_eliminatedMove),
  .io_out_bits_perfDebugInfo_renameTime(io_out_bits_perfDebugInfo_renameTime),
  .io_out_bits_perfDebugInfo_dispatchTime(io_out_bits_perfDebugInfo_dispatchTime),
  .io_out_bits_perfDebugInfo_enqRsTime(io_out_bits_perfDebugInfo_enqRsTime),
  .io_out_bits_perfDebugInfo_selectTime(io_out_bits_perfDebugInfo_selectTime),
  .io_out_bits_perfDebugInfo_issueTime(io_out_bits_perfDebugInfo_issueTime),
  .io_out_bits_perfDebugInfo_writebackTime(io_out_bits_perfDebugInfo_writebackTime),
  .io_out_bits_perfDebugInfo_runahead_checkpoint_id(io_out_bits_perfDebugInfo_runahead_checkpoint_id),
  .io_out_bits_perfDebugInfo_tlbFirstReqTime(io_out_bits_perfDebugInfo_tlbFirstReqTime),
  .io_out_bits_perfDebugInfo_tlbRespTime(io_out_bits_perfDebugInfo_tlbRespTime),
  .io_vxrm(io_vxrm)
);
integer count=0;
initial begin
  reset = 0;
  clock = 0;
  io_flush_valid = 0;
  io_flush_bits_isRVC = 0;
  io_flush_bits_robIdx_flag = 0;
  io_flush_bits_robIdx_value = 0;
  io_flush_bits_ftqIdx_flag = 0;
  io_flush_bits_ftqIdx_value = 0;
  io_flush_bits_ftqOffset = 0;
  io_flush_bits_level = 0;
  io_flush_bits_interrupt = 0;
  io_flush_bits_cfiUpdate_pc = 0;
  io_flush_bits_cfiUpdate_pd_valid = 0;
  io_flush_bits_cfiUpdate_pd_isRVC = 0;
  io_flush_bits_cfiUpdate_pd_brType = 0;
  io_flush_bits_cfiUpdate_pd_isCall = 0;
  io_flush_bits_cfiUpdate_pd_isRet = 0;
  io_flush_bits_cfiUpdate_ssp = 0;
  io_flush_bits_cfiUpdate_sctr = 0;
  io_flush_bits_cfiUpdate_TOSW_flag = 0;
  io_flush_bits_cfiUpdate_TOSW_value = 0;
  io_flush_bits_cfiUpdate_TOSR_flag = 0;
  io_flush_bits_cfiUpdate_TOSR_value = 0;
  io_flush_bits_cfiUpdate_NOS_flag = 0;
  io_flush_bits_cfiUpdate_NOS_value = 0;
  io_flush_bits_cfiUpdate_topAddr = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_17_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_16_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_15_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_14_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_13_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_12_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_11_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_10_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_9_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_8_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_7_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_6_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_5_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_4_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_3_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_2_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_1_folded_hist = 0;
  io_flush_bits_cfiUpdate_folded_hist_hist_0_folded_hist = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_5_bits_0 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_5_bits_1 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_5_bits_2 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_5_bits_3 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_4_bits_0 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_4_bits_1 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_4_bits_2 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_4_bits_3 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_3_bits_0 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_3_bits_1 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_3_bits_2 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_3_bits_3 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_2_bits_0 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_2_bits_1 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_2_bits_2 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_2_bits_3 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_1_bits_0 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_1_bits_1 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_1_bits_2 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_1_bits_3 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_0_bits_0 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_0_bits_1 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_0_bits_2 = 0;
  io_flush_bits_cfiUpdate_afhob_afhob_0_bits_3 = 0;
  io_flush_bits_cfiUpdate_lastBrNumOH = 0;
  io_flush_bits_cfiUpdate_ghr = 0;
  io_flush_bits_cfiUpdate_histPtr_flag = 0;
  io_flush_bits_cfiUpdate_histPtr_value = 0;
  io_flush_bits_cfiUpdate_specCnt_0 = 0;
  io_flush_bits_cfiUpdate_specCnt_1 = 0;
  io_flush_bits_cfiUpdate_br_hit = 0;
  io_flush_bits_cfiUpdate_jr_hit = 0;
  io_flush_bits_cfiUpdate_sc_hit = 0;
  io_flush_bits_cfiUpdate_predTaken = 0;
  io_flush_bits_cfiUpdate_target = 0;
  io_flush_bits_cfiUpdate_taken = 0;
  io_flush_bits_cfiUpdate_isMisPred = 0;
  io_flush_bits_cfiUpdate_shift = 0;
  io_flush_bits_cfiUpdate_addIntoHist = 0;
  io_flush_bits_cfiUpdate_backendIGPF = 0;
  io_flush_bits_cfiUpdate_backendIPF = 0;
  io_flush_bits_cfiUpdate_backendIAF = 0;
  io_flush_bits_fullTarget = 0;
  io_flush_bits_stFtqIdx_flag = 0;
  io_flush_bits_stFtqIdx_value = 0;
  io_flush_bits_stFtqOffset = 0;
  io_flush_bits_debug_runahead_checkpoint_id = 0;
  io_flush_bits_debugIsCtrl = 0;
  io_flush_bits_debugIsMemVio = 0;
  io_in_valid = 0;
  io_in_bits_ctrl_fuOpType = 0;
  io_in_bits_ctrl_robIdx_flag = 0;
  io_in_bits_ctrl_robIdx_value = 0;
  io_in_bits_ctrl_pdest = 0;
  io_in_bits_ctrl_vecWen = 0;
  io_in_bits_ctrl_v0Wen = 0;
  io_in_bits_ctrl_vpu_vill = 0;
  io_in_bits_ctrl_vpu_vma = 0;
  io_in_bits_ctrl_vpu_vta = 0;
  io_in_bits_ctrl_vpu_vsew = 0;
  io_in_bits_ctrl_vpu_vlmul = 0;
  io_in_bits_ctrl_vpu_specVill = 0;
  io_in_bits_ctrl_vpu_specVma = 0;
  io_in_bits_ctrl_vpu_specVta = 0;
  io_in_bits_ctrl_vpu_specVsew = 0;
  io_in_bits_ctrl_vpu_specVlmul = 0;
  io_in_bits_ctrl_vpu_vm = 0;
  io_in_bits_ctrl_vpu_vstart = 0;
  io_in_bits_ctrl_vpu_frm = 0;
  io_in_bits_ctrl_vpu_fpu_isFpToVecInst = 0;
  io_in_bits_ctrl_vpu_fpu_isFP32Instr = 0;
  io_in_bits_ctrl_vpu_fpu_isFP64Instr = 0;
  io_in_bits_ctrl_vpu_fpu_isReduction = 0;
  io_in_bits_ctrl_vpu_fpu_isFoldTo1_2 = 0;
  io_in_bits_ctrl_vpu_fpu_isFoldTo1_4 = 0;
  io_in_bits_ctrl_vpu_fpu_isFoldTo1_8 = 0;
  io_in_bits_ctrl_vpu_vxrm = 0;
  io_in_bits_ctrl_vpu_vuopIdx = 0;
  io_in_bits_ctrl_vpu_lastUop = 0;
  io_in_bits_ctrl_vpu_vmask = 0;
  io_in_bits_ctrl_vpu_vl = 0;
  io_in_bits_ctrl_vpu_nf = 0;
  io_in_bits_ctrl_vpu_veew = 0;
  io_in_bits_ctrl_vpu_isReverse = 0;
  io_in_bits_ctrl_vpu_isExt = 0;
  io_in_bits_ctrl_vpu_isNarrow = 0;
  io_in_bits_ctrl_vpu_isDstMask = 0;
  io_in_bits_ctrl_vpu_isOpMask = 0;
  io_in_bits_ctrl_vpu_isMove = 0;
  io_in_bits_ctrl_vpu_isDependOldVd = 0;
  io_in_bits_ctrl_vpu_isWritePartVd = 0;
  io_in_bits_ctrl_vpu_isVleff = 0;
  io_in_bits_ctrlPipe_0_fuOpType = 0;
  io_in_bits_ctrlPipe_0_robIdx_flag = 0;
  io_in_bits_ctrlPipe_0_robIdx_value = 0;
  io_in_bits_ctrlPipe_0_pdest = 0;
  io_in_bits_ctrlPipe_0_vecWen = 0;
  io_in_bits_ctrlPipe_0_v0Wen = 0;
  io_in_bits_ctrlPipe_0_vpu_vill = 0;
  io_in_bits_ctrlPipe_0_vpu_vma = 0;
  io_in_bits_ctrlPipe_0_vpu_vta = 0;
  io_in_bits_ctrlPipe_0_vpu_vsew = 0;
  io_in_bits_ctrlPipe_0_vpu_vlmul = 0;
  io_in_bits_ctrlPipe_0_vpu_specVill = 0;
  io_in_bits_ctrlPipe_0_vpu_specVma = 0;
  io_in_bits_ctrlPipe_0_vpu_specVta = 0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 0;
  io_in_bits_ctrlPipe_0_vpu_specVlmul = 0;
  io_in_bits_ctrlPipe_0_vpu_vm = 0;
  io_in_bits_ctrlPipe_0_vpu_vstart = 0;
  io_in_bits_ctrlPipe_0_vpu_frm = 0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFpToVecInst = 0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFP32Instr = 0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFP64Instr = 0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isReduction = 0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_2 = 0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_4 = 0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_8 = 0;
  io_in_bits_ctrlPipe_0_vpu_vxrm = 0;
  io_in_bits_ctrlPipe_0_vpu_vuopIdx = 0;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 0;
  io_in_bits_ctrlPipe_0_vpu_vmask = 0;
  io_in_bits_ctrlPipe_0_vpu_vl = 0;
  io_in_bits_ctrlPipe_0_vpu_nf = 0;
  io_in_bits_ctrlPipe_0_vpu_veew = 0;
  io_in_bits_ctrlPipe_0_vpu_isReverse = 0;
  io_in_bits_ctrlPipe_0_vpu_isExt = 0;
  io_in_bits_ctrlPipe_0_vpu_isNarrow = 0;
  io_in_bits_ctrlPipe_0_vpu_isDstMask = 0;
  io_in_bits_ctrlPipe_0_vpu_isOpMask = 0;
  io_in_bits_ctrlPipe_0_vpu_isMove = 0;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 0;
  io_in_bits_ctrlPipe_0_vpu_isWritePartVd = 0;
  io_in_bits_ctrlPipe_0_vpu_isVleff = 0;
  io_in_bits_ctrlPipe_1_fuOpType = 0;
  io_in_bits_ctrlPipe_1_robIdx_flag = 0;
  io_in_bits_ctrlPipe_1_robIdx_value = 0;
  io_in_bits_ctrlPipe_1_pdest = 0;
  io_in_bits_ctrlPipe_1_vecWen = 0;
  io_in_bits_ctrlPipe_1_v0Wen = 0;
  io_in_bits_ctrlPipe_1_vpu_vill = 0;
  io_in_bits_ctrlPipe_1_vpu_vma = 0;
  io_in_bits_ctrlPipe_1_vpu_vta = 0;
  io_in_bits_ctrlPipe_1_vpu_vsew = 0;
  io_in_bits_ctrlPipe_1_vpu_vlmul = 0;
  io_in_bits_ctrlPipe_1_vpu_specVill = 0;
  io_in_bits_ctrlPipe_1_vpu_specVma = 0;
  io_in_bits_ctrlPipe_1_vpu_specVta = 0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 0;
  io_in_bits_ctrlPipe_1_vpu_specVlmul = 0;
  io_in_bits_ctrlPipe_1_vpu_vm = 0;
  io_in_bits_ctrlPipe_1_vpu_vstart = 0;
  io_in_bits_ctrlPipe_1_vpu_frm = 0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFpToVecInst = 0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFP32Instr = 0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFP64Instr = 0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isReduction = 0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_2 = 0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_4 = 0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_8 = 0;
  io_in_bits_ctrlPipe_1_vpu_vxrm = 0;
  io_in_bits_ctrlPipe_1_vpu_vuopIdx = 0;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 0;
  io_in_bits_ctrlPipe_1_vpu_vmask = 0;
  io_in_bits_ctrlPipe_1_vpu_vl = 0;
  io_in_bits_ctrlPipe_1_vpu_nf = 0;
  io_in_bits_ctrlPipe_1_vpu_veew = 0;
  io_in_bits_ctrlPipe_1_vpu_isReverse = 0;
  io_in_bits_ctrlPipe_1_vpu_isExt = 0;
  io_in_bits_ctrlPipe_1_vpu_isNarrow = 0;
  io_in_bits_ctrlPipe_1_vpu_isDstMask = 0;
  io_in_bits_ctrlPipe_1_vpu_isOpMask = 0;
  io_in_bits_ctrlPipe_1_vpu_isMove = 0;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 0;
  io_in_bits_ctrlPipe_1_vpu_isWritePartVd = 0;
  io_in_bits_ctrlPipe_1_vpu_isVleff = 0;
  io_in_bits_validPipe_0 = 0;
  io_in_bits_validPipe_1 = 0;
  io_in_bits_data_src_4 = 0;
  io_in_bits_data_src_3 = 0;
  io_in_bits_data_src_2 = 0;
  io_in_bits_data_src_1 = 0;
  io_in_bits_data_src_0 = 0;
  io_in_bits_data_imm = 0;
  io_in_bits_dataPipe_0_src_4 = 0;
  io_in_bits_dataPipe_0_src_3 = 0;
  io_in_bits_dataPipe_0_src_2 = 0;
  io_in_bits_dataPipe_0_src_1 = 0;
  io_in_bits_dataPipe_0_src_0 = 0;
  io_in_bits_dataPipe_0_imm = 0;
  io_in_bits_dataPipe_1_src_4 = 0;
  io_in_bits_dataPipe_1_src_3 = 0;
  io_in_bits_dataPipe_1_src_2 = 0;
  io_in_bits_dataPipe_1_src_1 = 0;
  io_in_bits_dataPipe_1_src_0 = 0;
  io_in_bits_dataPipe_1_imm = 0;
  io_in_bits_perfDebugInfo_eliminatedMove = 0;
  io_in_bits_perfDebugInfo_renameTime = 0;
  io_in_bits_perfDebugInfo_dispatchTime = 0;
  io_in_bits_perfDebugInfo_enqRsTime = 0;
  io_in_bits_perfDebugInfo_selectTime = 0;
  io_in_bits_perfDebugInfo_issueTime = 0;
  io_in_bits_perfDebugInfo_writebackTime = 0;
  io_in_bits_perfDebugInfo_runahead_checkpoint_id = 0;
  io_in_bits_perfDebugInfo_tlbFirstReqTime = 0;
  io_in_bits_perfDebugInfo_tlbRespTime = 0;
  io_out_ready = 0;
  io_vxrm = 0;
  reset = 1;
  io_out_ready = 1;
  repeat (3) begin #5 clock=1; #5 clock=0; end
  reset = 0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_data_src_1 = 128'h380977e17db137f7;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_dataPipe_0_src_1 = 128'h380977e17db137f7;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_dataPipe_1_src_1 = 128'h380977e17db137f7;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffcf48) begin
    $display("FAIL op=120 sew=0 vl=8 got=%032h expected=000000000000000000000000ffffcf48 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h79;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_data_src_1 = 128'h59ca380977e17db137f7;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_dataPipe_0_src_1 = 128'h59ca380977e17db137f7;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_dataPipe_1_src_1 = 128'h59ca380977e17db137f7;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000ffffc99dffffa6d8) begin
    $display("FAIL op=121 sew=0 vl=8 got=%032h expected=0000000000000000ffffc99dffffa6d8 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h4;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffffc99dffffa6d8;
  io_in_bits_data_src_1 = 128'h694472d1a7d32946;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h4;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffffc99dffffa6d8;
  io_in_bits_dataPipe_0_src_1 = 128'h694472d1a7d32946;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h4;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffffc99dffffa6d8;
  io_in_bits_dataPipe_1_src_1 = 128'h694472d1a7d32946;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h4;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'hffffffffffffffffffffffffffffffff) !== 128'h000000000000000069443c6ea7d2d01e) begin
    $display("FAIL op=64 sew=2 vl=4 got=%032h expected=000000000000000069443c6ea7d2d01e valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7a;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_data_src_1 = 128'h59ca380977e17db137f7;
  io_in_bits_data_src_2 = 128'h694472d1a7d32946;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_dataPipe_0_src_1 = 128'h59ca380977e17db137f7;
  io_in_bits_dataPipe_0_src_2 = 128'h694472d1a7d32946;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_dataPipe_1_src_1 = 128'h59ca380977e17db137f7;
  io_in_bits_dataPipe_1_src_2 = 128'h694472d1a7d32946;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h000000000000000069443c6ea7d2d01e) begin
    $display("FAIL op=122 sew=0 vl=8 got=%032h expected=000000000000000069443c6ea7d2d01e valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7b;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_data_src_1 = 128'h380977e17db137f7;
  io_in_bits_data_src_2 = 128'h694472d1a7d32946;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_dataPipe_0_src_1 = 128'h380977e17db137f7;
  io_in_bits_dataPipe_0_src_2 = 128'h694472d1a7d32946;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h9d38474987b0ba6b;
  io_in_bits_dataPipe_1_src_1 = 128'h380977e17db137f7;
  io_in_bits_dataPipe_1_src_2 = 128'h694472d1a7d32946;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000a7d2f88e) begin
    $display("FAIL op=123 sew=0 vl=8 got=%032h expected=000000000000000000000000a7d2f88e valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_data_src_1 = 128'h1e044140ddc98f59;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_dataPipe_0_src_1 = 128'h1e044140ddc98f59;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_dataPipe_1_src_1 = 128'h1e044140ddc98f59;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffe5e4) begin
    $display("FAIL op=120 sew=0 vl=8 got=%032h expected=000000000000000000000000ffffe5e4 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h79;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_data_src_1 = 128'h9ac91e044140ddc98f59;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_dataPipe_0_src_1 = 128'h9ac91e044140ddc98f59;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_dataPipe_1_src_1 = 128'h9ac91e044140ddc98f59;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000000005de0000384b) begin
    $display("FAIL op=121 sew=0 vl=8 got=%032h expected=0000000000000000000005de0000384b valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h4;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h5de0000384b;
  io_in_bits_data_src_1 = 128'hd9cf7a0c449ab166;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h4;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h5de0000384b;
  io_in_bits_dataPipe_0_src_1 = 128'hd9cf7a0c449ab166;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h4;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h5de0000384b;
  io_in_bits_dataPipe_1_src_1 = 128'hd9cf7a0c449ab166;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h4;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'hffffffffffffffffffffffffffffffff) !== 128'h0000000000000000d9cf7fea449ae9b1) begin
    $display("FAIL op=64 sew=2 vl=4 got=%032h expected=0000000000000000d9cf7fea449ae9b1 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7a;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_data_src_1 = 128'h9ac91e044140ddc98f59;
  io_in_bits_data_src_2 = 128'hd9cf7a0c449ab166;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_dataPipe_0_src_1 = 128'h9ac91e044140ddc98f59;
  io_in_bits_dataPipe_0_src_2 = 128'hd9cf7a0c449ab166;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_dataPipe_1_src_1 = 128'h9ac91e044140ddc98f59;
  io_in_bits_dataPipe_1_src_2 = 128'hd9cf7a0c449ab166;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000d9cf7fea449ae9b1) begin
    $display("FAIL op=122 sew=0 vl=8 got=%032h expected=0000000000000000d9cf7fea449ae9b1 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7b;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_data_src_1 = 128'h1e044140ddc98f59;
  io_in_bits_data_src_2 = 128'hd9cf7a0c449ab166;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_dataPipe_0_src_1 = 128'h1e044140ddc98f59;
  io_in_bits_dataPipe_0_src_2 = 128'hd9cf7a0c449ab166;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'he3f22aacd42d5756;
  io_in_bits_dataPipe_1_src_1 = 128'h1e044140ddc98f59;
  io_in_bits_dataPipe_1_src_2 = 128'hd9cf7a0c449ab166;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000449a974a) begin
    $display("FAIL op=123 sew=0 vl=8 got=%032h expected=000000000000000000000000449a974a valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_data_src_1 = 128'h17834983ba39b0ac;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_dataPipe_0_src_1 = 128'h17834983ba39b0ac;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_dataPipe_1_src_1 = 128'h17834983ba39b0ac;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000000000a52) begin
    $display("FAIL op=120 sew=0 vl=8 got=%032h expected=00000000000000000000000000000a52 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h79;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_data_src_1 = 128'hcc9917834983ba39b0ac;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_dataPipe_0_src_1 = 128'hcc9917834983ba39b0ac;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_dataPipe_1_src_1 = 128'hcc9917834983ba39b0ac;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h000000000000000000000fd500000b7d) begin
    $display("FAIL op=121 sew=0 vl=8 got=%032h expected=000000000000000000000fd500000b7d valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h4;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hfd500000b7d;
  io_in_bits_data_src_1 = 128'hf4595731d119cf3b;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h4;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hfd500000b7d;
  io_in_bits_dataPipe_0_src_1 = 128'hf4595731d119cf3b;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h4;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hfd500000b7d;
  io_in_bits_dataPipe_1_src_1 = 128'hf4595731d119cf3b;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h4;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'hffffffffffffffffffffffffffffffff) !== 128'h0000000000000000f4596706d119dab8) begin
    $display("FAIL op=64 sew=2 vl=4 got=%032h expected=0000000000000000f4596706d119dab8 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7a;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_data_src_1 = 128'hcc9917834983ba39b0ac;
  io_in_bits_data_src_2 = 128'hf4595731d119cf3b;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_dataPipe_0_src_1 = 128'hcc9917834983ba39b0ac;
  io_in_bits_dataPipe_0_src_2 = 128'hf4595731d119cf3b;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_dataPipe_1_src_1 = 128'hcc9917834983ba39b0ac;
  io_in_bits_dataPipe_1_src_2 = 128'hf4595731d119cf3b;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000f4596706d119dab8) begin
    $display("FAIL op=122 sew=0 vl=8 got=%032h expected=0000000000000000f4596706d119dab8 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7b;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_data_src_1 = 128'h17834983ba39b0ac;
  io_in_bits_data_src_2 = 128'hf4595731d119cf3b;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_dataPipe_0_src_1 = 128'h17834983ba39b0ac;
  io_in_bits_dataPipe_0_src_2 = 128'hf4595731d119cf3b;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'ha4abf5e19feb3f71;
  io_in_bits_dataPipe_1_src_1 = 128'h17834983ba39b0ac;
  io_in_bits_dataPipe_1_src_2 = 128'hf4595731d119cf3b;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000d119d98d) begin
    $display("FAIL op=123 sew=0 vl=8 got=%032h expected=000000000000000000000000d119d98d valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_data_src_1 = 128'h5c4d98253d98774c;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_dataPipe_0_src_1 = 128'h5c4d98253d98774c;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_dataPipe_1_src_1 = 128'h5c4d98253d98774c;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffebe1) begin
    $display("FAIL op=120 sew=0 vl=8 got=%032h expected=000000000000000000000000ffffebe1 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h79;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_data_src_1 = 128'h3c6c5c4d98253d98774c;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_dataPipe_0_src_1 = 128'h3c6c5c4d98253d98774c;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_dataPipe_1_src_1 = 128'h3c6c5c4d98253d98774c;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h000000000000000000000fd6ffffee51) begin
    $display("FAIL op=121 sew=0 vl=8 got=%032h expected=000000000000000000000fd6ffffee51 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h4;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hfd6ffffee51;
  io_in_bits_data_src_1 = 128'hc8ce4055b0686f39;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h4;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hfd6ffffee51;
  io_in_bits_dataPipe_0_src_1 = 128'hc8ce4055b0686f39;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h4;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hfd6ffffee51;
  io_in_bits_dataPipe_1_src_1 = 128'hc8ce4055b0686f39;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h4;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'hffffffffffffffffffffffffffffffff) !== 128'h0000000000000000c8ce502bb0685d8a) begin
    $display("FAIL op=64 sew=2 vl=4 got=%032h expected=0000000000000000c8ce502bb0685d8a valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7a;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_data_src_1 = 128'h3c6c5c4d98253d98774c;
  io_in_bits_data_src_2 = 128'hc8ce4055b0686f39;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_dataPipe_0_src_1 = 128'h3c6c5c4d98253d98774c;
  io_in_bits_dataPipe_0_src_2 = 128'hc8ce4055b0686f39;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_dataPipe_1_src_1 = 128'h3c6c5c4d98253d98774c;
  io_in_bits_dataPipe_1_src_2 = 128'hc8ce4055b0686f39;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000c8ce502bb0685d8a) begin
    $display("FAIL op=122 sew=0 vl=8 got=%032h expected=0000000000000000c8ce502bb0685d8a valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7b;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_data_src_1 = 128'h5c4d98253d98774c;
  io_in_bits_data_src_2 = 128'hc8ce4055b0686f39;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_dataPipe_0_src_1 = 128'h5c4d98253d98774c;
  io_in_bits_dataPipe_0_src_2 = 128'hc8ce4055b0686f39;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h5541efeab4f096d4;
  io_in_bits_dataPipe_1_src_1 = 128'h5c4d98253d98774c;
  io_in_bits_dataPipe_1_src_2 = 128'hc8ce4055b0686f39;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000b0685b1a) begin
    $display("FAIL op=123 sew=0 vl=8 got=%032h expected=000000000000000000000000b0685b1a valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_data_src_1 = 128'had93947926c15306;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_dataPipe_0_src_1 = 128'had93947926c15306;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_dataPipe_1_src_1 = 128'had93947926c15306;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h0000000000000000000000000000317f) begin
    $display("FAIL op=120 sew=0 vl=8 got=%032h expected=0000000000000000000000000000317f valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h79;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_data_src_1 = 128'h9acaad93947926c15306;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_dataPipe_0_src_1 = 128'h9acaad93947926c15306;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_dataPipe_1_src_1 = 128'h9acaad93947926c15306;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h000000000000000000003452ffffff8c) begin
    $display("FAIL op=121 sew=0 vl=8 got=%032h expected=000000000000000000003452ffffff8c valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h4;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h3452ffffff8c;
  io_in_bits_data_src_1 = 128'h7baca0c1b775de5;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h4;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h3452ffffff8c;
  io_in_bits_dataPipe_0_src_1 = 128'h7baca0c1b775de5;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h4;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h3452ffffff8c;
  io_in_bits_dataPipe_1_src_1 = 128'h7baca0c1b775de5;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h4;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'hffffffffffffffffffffffffffffffff) !== 128'h000000000000000007bafe5e1b775d71) begin
    $display("FAIL op=64 sew=2 vl=4 got=%032h expected=000000000000000007bafe5e1b775d71 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7a;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_data_src_1 = 128'h9acaad93947926c15306;
  io_in_bits_data_src_2 = 128'h7baca0c1b775de5;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_dataPipe_0_src_1 = 128'h9acaad93947926c15306;
  io_in_bits_dataPipe_0_src_2 = 128'h7baca0c1b775de5;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_dataPipe_1_src_1 = 128'h9acaad93947926c15306;
  io_in_bits_dataPipe_1_src_2 = 128'h7baca0c1b775de5;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h000000000000000007bafe5e1b775d71) begin
    $display("FAIL op=122 sew=0 vl=8 got=%032h expected=000000000000000007bafe5e1b775d71 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7b;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_data_src_1 = 128'had93947926c15306;
  io_in_bits_data_src_2 = 128'h7baca0c1b775de5;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_dataPipe_0_src_1 = 128'had93947926c15306;
  io_in_bits_dataPipe_0_src_2 = 128'h7baca0c1b775de5;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h1b9d7d4d9fde705c;
  io_in_bits_dataPipe_1_src_1 = 128'had93947926c15306;
  io_in_bits_dataPipe_1_src_2 = 128'h7baca0c1b775de5;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h0000000000000000000000001b778f64) begin
    $display("FAIL op=123 sew=0 vl=8 got=%032h expected=0000000000000000000000001b778f64 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'haacf31783217eaa1;
  io_in_bits_data_src_1 = 128'h61a7854f66f94c36;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'haacf31783217eaa1;
  io_in_bits_dataPipe_0_src_1 = 128'h61a7854f66f94c36;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'haacf31783217eaa1;
  io_in_bits_dataPipe_1_src_1 = 128'h61a7854f66f94c36;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000fffff6a9) begin
    $display("FAIL op=120 sew=0 vl=8 got=%032h expected=000000000000000000000000fffff6a9 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h79;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'haacf31783217eaa1;
  io_in_bits_data_src_1 = 128'h9a6361a7854f66f94c36;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'haacf31783217eaa1;
  io_in_bits_dataPipe_0_src_1 = 128'h9a6361a7854f66f94c36;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'haacf31783217eaa1;
  io_in_bits_dataPipe_1_src_1 = 128'h9a6361a7854f66f94c36;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000ffff96e2ffffd091) begin
    $display("FAIL op=121 sew=0 vl=8 got=%032h expected=0000000000000000ffff96e2ffffd091 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h4;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffff96e2ffffd091;
  io_in_bits_data_src_1 = 128'hb8097141b3cf0514;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h4;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffff96e2ffffd091;
  io_in_bits_dataPipe_0_src_1 = 128'hb8097141b3cf0514;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h4;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffff96e2ffffd091;
  io_in_bits_dataPipe_1_src_1 = 128'hb8097141b3cf0514;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h4;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'hffffffffffffffffffffffffffffffff) !== 128'h0000000000000000b8090823b3ced5a5) begin
    $display("FAIL op=64 sew=2 vl=4 got=%032h expected=0000000000000000b8090823b3ced5a5 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7a;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'haacf31783217eaa1;
  io_in_bits_data_src_1 = 128'h9a6361a7854f66f94c36;
  io_in_bits_data_src_2 = 128'hb8097141b3cf0514;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'haacf31783217eaa1;
  io_in_bits_dataPipe_0_src_1 = 128'h9a6361a7854f66f94c36;
  io_in_bits_dataPipe_0_src_2 = 128'hb8097141b3cf0514;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'haacf31783217eaa1;
  io_in_bits_dataPipe_1_src_1 = 128'h9a6361a7854f66f94c36;
  io_in_bits_dataPipe_1_src_2 = 128'hb8097141b3cf0514;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000b8090823b3ced5a5) begin
    $display("FAIL op=122 sew=0 vl=8 got=%032h expected=0000000000000000b8090823b3ced5a5 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7b;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'haacf31783217eaa1;
  io_in_bits_data_src_1 = 128'h61a7854f66f94c36;
  io_in_bits_data_src_2 = 128'hb8097141b3cf0514;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'haacf31783217eaa1;
  io_in_bits_dataPipe_0_src_1 = 128'h61a7854f66f94c36;
  io_in_bits_dataPipe_0_src_2 = 128'hb8097141b3cf0514;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'haacf31783217eaa1;
  io_in_bits_dataPipe_1_src_1 = 128'h61a7854f66f94c36;
  io_in_bits_dataPipe_1_src_2 = 128'hb8097141b3cf0514;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000b3cefbbd) begin
    $display("FAIL op=123 sew=0 vl=8 got=%032h expected=000000000000000000000000b3cefbbd valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_data_src_1 = 128'hfbc6eccf41b17c6c;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_dataPipe_0_src_1 = 128'hfbc6eccf41b17c6c;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_dataPipe_1_src_1 = 128'hfbc6eccf41b17c6c;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffb733) begin
    $display("FAIL op=120 sew=0 vl=8 got=%032h expected=000000000000000000000000ffffb733 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h79;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_data_src_1 = 128'ha959fbc6eccf41b17c6c;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_dataPipe_0_src_1 = 128'ha959fbc6eccf41b17c6c;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_dataPipe_1_src_1 = 128'ha959fbc6eccf41b17c6c;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000ffffff86ffffe508) begin
    $display("FAIL op=121 sew=0 vl=8 got=%032h expected=0000000000000000ffffff86ffffe508 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h4;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffffff86ffffe508;
  io_in_bits_data_src_1 = 128'hb38389c1f1b32535;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h4;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffffff86ffffe508;
  io_in_bits_dataPipe_0_src_1 = 128'hb38389c1f1b32535;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h4;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffffff86ffffe508;
  io_in_bits_dataPipe_1_src_1 = 128'hb38389c1f1b32535;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h4;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'hffffffffffffffffffffffffffffffff) !== 128'h0000000000000000b3838947f1b30a3d) begin
    $display("FAIL op=64 sew=2 vl=4 got=%032h expected=0000000000000000b3838947f1b30a3d valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7a;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_data_src_1 = 128'ha959fbc6eccf41b17c6c;
  io_in_bits_data_src_2 = 128'hb38389c1f1b32535;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_dataPipe_0_src_1 = 128'ha959fbc6eccf41b17c6c;
  io_in_bits_dataPipe_0_src_2 = 128'hb38389c1f1b32535;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_dataPipe_1_src_1 = 128'ha959fbc6eccf41b17c6c;
  io_in_bits_dataPipe_1_src_2 = 128'hb38389c1f1b32535;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000b3838947f1b30a3d) begin
    $display("FAIL op=122 sew=0 vl=8 got=%032h expected=0000000000000000b3838947f1b30a3d valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7b;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_data_src_1 = 128'hfbc6eccf41b17c6c;
  io_in_bits_data_src_2 = 128'hb38389c1f1b32535;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_dataPipe_0_src_1 = 128'hfbc6eccf41b17c6c;
  io_in_bits_dataPipe_0_src_2 = 128'hb38389c1f1b32535;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h4f786da09fa3dba1;
  io_in_bits_dataPipe_1_src_1 = 128'hfbc6eccf41b17c6c;
  io_in_bits_dataPipe_1_src_2 = 128'hb38389c1f1b32535;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000f1b2dc68) begin
    $display("FAIL op=123 sew=0 vl=8 got=%032h expected=000000000000000000000000f1b2dc68 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_data_src_1 = 128'hd020511609f7605b;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_dataPipe_0_src_1 = 128'hd020511609f7605b;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_dataPipe_1_src_1 = 128'hd020511609f7605b;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h0000000000000000000000000000035f) begin
    $display("FAIL op=120 sew=0 vl=8 got=%032h expected=0000000000000000000000000000035f valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h79;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_data_src_1 = 128'haa99d020511609f7605b;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_dataPipe_0_src_1 = 128'haa99d020511609f7605b;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h79;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_dataPipe_1_src_1 = 128'haa99d020511609f7605b;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h000000000000000000001324ffffdd5f) begin
    $display("FAIL op=121 sew=0 vl=8 got=%032h expected=000000000000000000001324ffffdd5f valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h4;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h1324ffffdd5f;
  io_in_bits_data_src_1 = 128'h697eeb90306f2cf7;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h4;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h1324ffffdd5f;
  io_in_bits_dataPipe_0_src_1 = 128'h697eeb90306f2cf7;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h4;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h4;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h1324ffffdd5f;
  io_in_bits_dataPipe_1_src_1 = 128'h697eeb90306f2cf7;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h4;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'hffffffffffffffffffffffffffffffff) !== 128'h0000000000000000697efeb4306f0a56) begin
    $display("FAIL op=64 sew=2 vl=4 got=%032h expected=0000000000000000697efeb4306f0a56 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7a;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_data_src_1 = 128'haa99d020511609f7605b;
  io_in_bits_data_src_2 = 128'h697eeb90306f2cf7;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_dataPipe_0_src_1 = 128'haa99d020511609f7605b;
  io_in_bits_dataPipe_0_src_2 = 128'h697eeb90306f2cf7;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7a;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_dataPipe_1_src_1 = 128'haa99d020511609f7605b;
  io_in_bits_dataPipe_1_src_2 = 128'h697eeb90306f2cf7;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h0000000000000000ffffffffffffffff) !== 128'h0000000000000000697efeb4306f0a56) begin
    $display("FAIL op=122 sew=0 vl=8 got=%032h expected=0000000000000000697efeb4306f0a56 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h7b;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h1;
  io_in_bits_data_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_data_src_1 = 128'hd020511609f7605b;
  io_in_bits_data_src_2 = 128'h697eeb90306f2cf7;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_0_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_dataPipe_0_src_1 = 128'hd020511609f7605b;
  io_in_bits_dataPipe_0_src_2 = 128'h697eeb90306f2cf7;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h7b;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h1;
  io_in_bits_dataPipe_1_src_0 = 128'h8ca40be8e8172ac1;
  io_in_bits_dataPipe_1_src_1 = 128'hd020511609f7605b;
  io_in_bits_dataPipe_1_src_2 = 128'h697eeb90306f2cf7;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #5 clock=1; #5 clock=0; #5 clock=1; #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000306f3056) begin
    $display("FAIL op=123 sew=0 vl=8 got=%032h expected=000000000000000000000000306f3056 valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end
  count=count+1; #4 clock=0;
  $display("GATE PILOT PASS stage4 cases=%0d (held inputs; not pipeline timing)",count);
$finish;
end
endmodule
