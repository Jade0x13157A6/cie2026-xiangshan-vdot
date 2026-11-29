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
  reset = 1'h0;
  clock = 1'h0;
  io_flush_valid = 1'h0;
  io_flush_bits_isRVC = 1'h0;
  io_flush_bits_robIdx_flag = 1'h0;
  io_flush_bits_robIdx_value = 8'h0;
  io_flush_bits_ftqIdx_flag = 1'h0;
  io_flush_bits_ftqIdx_value = 6'h0;
  io_flush_bits_ftqOffset = 4'h0;
  io_flush_bits_level = 1'h0;
  io_flush_bits_interrupt = 1'h0;
  io_flush_bits_cfiUpdate_pc = 50'h0;
  io_flush_bits_cfiUpdate_pd_valid = 1'h0;
  io_flush_bits_cfiUpdate_pd_isRVC = 1'h0;
  io_flush_bits_cfiUpdate_pd_brType = 2'h0;
  io_flush_bits_cfiUpdate_pd_isCall = 1'h0;
  io_flush_bits_cfiUpdate_pd_isRet = 1'h0;
  io_flush_bits_cfiUpdate_ssp = 4'h0;
  io_flush_bits_cfiUpdate_sctr = 3'h0;
  io_flush_bits_cfiUpdate_TOSW_flag = 1'h0;
  io_flush_bits_cfiUpdate_TOSW_value = 5'h0;
  io_flush_bits_cfiUpdate_TOSR_flag = 1'h0;
  io_flush_bits_cfiUpdate_TOSR_value = 5'h0;
  io_flush_bits_cfiUpdate_NOS_flag = 1'h0;
  io_flush_bits_cfiUpdate_NOS_value = 5'h0;
  io_flush_bits_cfiUpdate_topAddr = 50'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_17_folded_hist = 11'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_16_folded_hist = 11'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_15_folded_hist = 7'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_14_folded_hist = 8'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_13_folded_hist = 9'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_12_folded_hist = 4'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_11_folded_hist = 8'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_10_folded_hist = 9'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_9_folded_hist = 7'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_8_folded_hist = 8'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_7_folded_hist = 7'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_6_folded_hist = 9'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_5_folded_hist = 7'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_4_folded_hist = 8'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_3_folded_hist = 8'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_2_folded_hist = 8'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_1_folded_hist = 11'h0;
  io_flush_bits_cfiUpdate_folded_hist_hist_0_folded_hist = 8'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_5_bits_0 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_5_bits_1 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_5_bits_2 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_5_bits_3 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_4_bits_0 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_4_bits_1 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_4_bits_2 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_4_bits_3 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_3_bits_0 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_3_bits_1 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_3_bits_2 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_3_bits_3 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_2_bits_0 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_2_bits_1 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_2_bits_2 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_2_bits_3 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_1_bits_0 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_1_bits_1 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_1_bits_2 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_1_bits_3 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_0_bits_0 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_0_bits_1 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_0_bits_2 = 1'h0;
  io_flush_bits_cfiUpdate_afhob_afhob_0_bits_3 = 1'h0;
  io_flush_bits_cfiUpdate_lastBrNumOH = 3'h0;
  io_flush_bits_cfiUpdate_ghr = 4'h0;
  io_flush_bits_cfiUpdate_histPtr_flag = 1'h0;
  io_flush_bits_cfiUpdate_histPtr_value = 8'h0;
  io_flush_bits_cfiUpdate_specCnt_0 = 10'h0;
  io_flush_bits_cfiUpdate_specCnt_1 = 10'h0;
  io_flush_bits_cfiUpdate_br_hit = 1'h0;
  io_flush_bits_cfiUpdate_jr_hit = 1'h0;
  io_flush_bits_cfiUpdate_sc_hit = 1'h0;
  io_flush_bits_cfiUpdate_predTaken = 1'h0;
  io_flush_bits_cfiUpdate_target = 50'h0;
  io_flush_bits_cfiUpdate_taken = 1'h0;
  io_flush_bits_cfiUpdate_isMisPred = 1'h0;
  io_flush_bits_cfiUpdate_shift = 2'h0;
  io_flush_bits_cfiUpdate_addIntoHist = 1'h0;
  io_flush_bits_cfiUpdate_backendIGPF = 1'h0;
  io_flush_bits_cfiUpdate_backendIPF = 1'h0;
  io_flush_bits_cfiUpdate_backendIAF = 1'h0;
  io_flush_bits_fullTarget = 64'h0;
  io_flush_bits_stFtqIdx_flag = 1'h0;
  io_flush_bits_stFtqIdx_value = 6'h0;
  io_flush_bits_stFtqOffset = 4'h0;
  io_flush_bits_debug_runahead_checkpoint_id = 64'h0;
  io_flush_bits_debugIsCtrl = 1'h0;
  io_flush_bits_debugIsMemVio = 1'h0;
  io_in_valid = 1'h0;
  io_in_bits_ctrl_fuOpType = 9'h0;
  io_in_bits_ctrl_robIdx_flag = 1'h0;
  io_in_bits_ctrl_robIdx_value = 8'h0;
  io_in_bits_ctrl_pdest = 8'h0;
  io_in_bits_ctrl_vecWen = 1'h0;
  io_in_bits_ctrl_v0Wen = 1'h0;
  io_in_bits_ctrl_vpu_vill = 1'h0;
  io_in_bits_ctrl_vpu_vma = 1'h0;
  io_in_bits_ctrl_vpu_vta = 1'h0;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_vlmul = 3'h0;
  io_in_bits_ctrl_vpu_specVill = 1'h0;
  io_in_bits_ctrl_vpu_specVma = 1'h0;
  io_in_bits_ctrl_vpu_specVta = 1'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_specVlmul = 3'h0;
  io_in_bits_ctrl_vpu_vm = 1'h0;
  io_in_bits_ctrl_vpu_vstart = 8'h0;
  io_in_bits_ctrl_vpu_frm = 3'h0;
  io_in_bits_ctrl_vpu_fpu_isFpToVecInst = 1'h0;
  io_in_bits_ctrl_vpu_fpu_isFP32Instr = 1'h0;
  io_in_bits_ctrl_vpu_fpu_isFP64Instr = 1'h0;
  io_in_bits_ctrl_vpu_fpu_isReduction = 1'h0;
  io_in_bits_ctrl_vpu_fpu_isFoldTo1_2 = 1'h0;
  io_in_bits_ctrl_vpu_fpu_isFoldTo1_4 = 1'h0;
  io_in_bits_ctrl_vpu_fpu_isFoldTo1_8 = 1'h0;
  io_in_bits_ctrl_vpu_vxrm = 2'h0;
  io_in_bits_ctrl_vpu_vuopIdx = 7'h0;
  io_in_bits_ctrl_vpu_lastUop = 1'h0;
  io_in_bits_ctrl_vpu_vmask = 128'h0;
  io_in_bits_ctrl_vpu_vl = 8'h0;
  io_in_bits_ctrl_vpu_nf = 3'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_isReverse = 1'h0;
  io_in_bits_ctrl_vpu_isExt = 1'h0;
  io_in_bits_ctrl_vpu_isNarrow = 1'h0;
  io_in_bits_ctrl_vpu_isDstMask = 1'h0;
  io_in_bits_ctrl_vpu_isOpMask = 1'h0;
  io_in_bits_ctrl_vpu_isMove = 1'h0;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_ctrl_vpu_isWritePartVd = 1'h0;
  io_in_bits_ctrl_vpu_isVleff = 1'h0;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h0;
  io_in_bits_ctrlPipe_0_robIdx_flag = 1'h0;
  io_in_bits_ctrlPipe_0_robIdx_value = 8'h0;
  io_in_bits_ctrlPipe_0_pdest = 8'h0;
  io_in_bits_ctrlPipe_0_vecWen = 1'h0;
  io_in_bits_ctrlPipe_0_v0Wen = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_vill = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_vma = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_vta = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vlmul = 3'h0;
  io_in_bits_ctrlPipe_0_vpu_specVill = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_specVma = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_specVta = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVlmul = 3'h0;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_vstart = 8'h0;
  io_in_bits_ctrlPipe_0_vpu_frm = 3'h0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFpToVecInst = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFP32Instr = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFP64Instr = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isReduction = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_2 = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_4 = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_fpu_isFoldTo1_8 = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_vxrm = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vuopIdx = 7'h0;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h0;
  io_in_bits_ctrlPipe_0_vpu_nf = 3'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_isReverse = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_isExt = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_isNarrow = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_isDstMask = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_isOpMask = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_isMove = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_isWritePartVd = 1'h0;
  io_in_bits_ctrlPipe_0_vpu_isVleff = 1'h0;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h0;
  io_in_bits_ctrlPipe_1_robIdx_flag = 1'h0;
  io_in_bits_ctrlPipe_1_robIdx_value = 8'h0;
  io_in_bits_ctrlPipe_1_pdest = 8'h0;
  io_in_bits_ctrlPipe_1_vecWen = 1'h0;
  io_in_bits_ctrlPipe_1_v0Wen = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_vill = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_vma = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_vta = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vlmul = 3'h0;
  io_in_bits_ctrlPipe_1_vpu_specVill = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_specVma = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_specVta = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVlmul = 3'h0;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_vstart = 8'h0;
  io_in_bits_ctrlPipe_1_vpu_frm = 3'h0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFpToVecInst = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFP32Instr = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFP64Instr = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isReduction = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_2 = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_4 = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_fpu_isFoldTo1_8 = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_vxrm = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vuopIdx = 7'h0;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h0;
  io_in_bits_ctrlPipe_1_vpu_nf = 3'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_isReverse = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_isExt = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_isNarrow = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_isDstMask = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_isOpMask = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_isMove = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_isWritePartVd = 1'h0;
  io_in_bits_ctrlPipe_1_vpu_isVleff = 1'h0;
  io_in_bits_validPipe_0 = 1'h0;
  io_in_bits_validPipe_1 = 1'h0;
  io_in_bits_data_src_4 = 8'h0;
  io_in_bits_data_src_3 = 128'h0;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_1 = 128'h0;
  io_in_bits_data_src_0 = 128'h0;
  io_in_bits_data_imm = 128'h0;
  io_in_bits_dataPipe_0_src_4 = 8'h0;
  io_in_bits_dataPipe_0_src_3 = 128'h0;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_1 = 128'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h0;
  io_in_bits_dataPipe_0_imm = 128'h0;
  io_in_bits_dataPipe_1_src_4 = 8'h0;
  io_in_bits_dataPipe_1_src_3 = 128'h0;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_1 = 128'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h0;
  io_in_bits_dataPipe_1_imm = 128'h0;
  io_in_bits_perfDebugInfo_eliminatedMove = 1'h0;
  io_in_bits_perfDebugInfo_renameTime = 64'h0;
  io_in_bits_perfDebugInfo_dispatchTime = 64'h0;
  io_in_bits_perfDebugInfo_enqRsTime = 64'h0;
  io_in_bits_perfDebugInfo_selectTime = 64'h0;
  io_in_bits_perfDebugInfo_issueTime = 64'h0;
  io_in_bits_perfDebugInfo_writebackTime = 64'h0;
  io_in_bits_perfDebugInfo_runahead_checkpoint_id = 64'h0;
  io_in_bits_perfDebugInfo_tlbFirstReqTime = 64'h0;
  io_in_bits_perfDebugInfo_tlbRespTime = 64'h0;
  io_out_ready = 1'h0;
  io_vxrm = 2'h0;
  reset=1; io_out_ready=1;
  repeat(3) begin #5 clock=1; #5 clock=0; end
  reset=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h0;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hf79d38474987b0ba;
  io_in_bits_data_src_1 = 128'h97380977e17db137;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'h0;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hf79d38474987b0ba;
  io_in_bits_dataPipe_0_src_1 = 128'h97380977e17db137;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h0;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hf79d38474987b0ba;
  io_in_bits_dataPipe_1_src_1 = 128'h97380977e17db137;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h00 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffd6bc) begin
    $display("FAIL cycle=0 op=120 tag=%h got=%h expected=000000000000000000000000ffffd6bc valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h1;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffffd6bc;
  io_in_bits_data_src_1 = 128'h75ffc53d;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h1;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffffd6bc;
  io_in_bits_dataPipe_0_src_1 = 128'h75ffc53d;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h1;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffffd6bc;
  io_in_bits_dataPipe_1_src_1 = 128'h75ffc53d;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h01 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ff9bf9) begin
    $display("FAIL cycle=1 op=64 tag=%h got=%h expected=00000000000000000000000075ff9bf9 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h2;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h8f59e3f22aacd42d;
  io_in_bits_data_src_1 = 128'hf3f11e044140ddc9;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'h2;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h8f59e3f22aacd42d;
  io_in_bits_dataPipe_0_src_1 = 128'hf3f11e044140ddc9;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h2;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h8f59e3f22aacd42d;
  io_in_bits_dataPipe_1_src_1 = 128'hf3f11e044140ddc9;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h02 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffeeeb) begin
    $display("FAIL cycle=2 op=120 tag=%h got=%h expected=000000000000000000000000ffffeeeb valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h3;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffffeeeb;
  io_in_bits_data_src_1 = 128'h75ff9bf9;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h3;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffffeeeb;
  io_in_bits_dataPipe_0_src_1 = 128'h75ff9bf9;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h3;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffffeeeb;
  io_in_bits_dataPipe_1_src_1 = 128'h75ff9bf9;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h03 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ff8ae4) begin
    $display("FAIL cycle=3 op=64 tag=%h got=%h expected=00000000000000000000000075ff8ae4 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h4;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'haca4abf5e19feb3f;
  io_in_bits_data_src_1 = 128'h4e17834983ba39b0;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'h4;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'haca4abf5e19feb3f;
  io_in_bits_dataPipe_0_src_1 = 128'h4e17834983ba39b0;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h4;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'haca4abf5e19feb3f;
  io_in_bits_dataPipe_1_src_1 = 128'h4e17834983ba39b0;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h04 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000000015ce) begin
    $display("FAIL cycle=4 op=120 tag=%h got=%h expected=000000000000000000000000000015ce valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h5;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h15ce;
  io_in_bits_data_src_1 = 128'h75ff8ae4;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h5;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h15ce;
  io_in_bits_dataPipe_0_src_1 = 128'h75ff8ae4;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h5;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h15ce;
  io_in_bits_dataPipe_1_src_1 = 128'h75ff8ae4;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h05 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ffa0b2) begin
    $display("FAIL cycle=5 op=64 tag=%h got=%h expected=00000000000000000000000075ffa0b2 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h6;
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
  io_in_bits_ctrlPipe_0_pdest = 8'h6;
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
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h6;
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
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h06 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffebe1) begin
    $display("FAIL cycle=6 op=120 tag=%h got=%h expected=000000000000000000000000ffffebe1 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h7;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffffebe1;
  io_in_bits_data_src_1 = 128'h75ffa0b2;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h7;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffffebe1;
  io_in_bits_dataPipe_0_src_1 = 128'h75ffa0b2;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h7;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffffebe1;
  io_in_bits_dataPipe_1_src_1 = 128'h75ffa0b2;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h07 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ff8c93) begin
    $display("FAIL cycle=7 op=64 tag=%h got=%h expected=00000000000000000000000075ff8c93 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  #3.999; clock=0;
  $dumpfile("activity.raw.vcd");
  $dumpvars(0,dut);
  $display("MEASUREMENT BEGIN t_ps=%0t",$time);
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h8;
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
  io_in_bits_ctrlPipe_0_pdest = 8'h8;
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
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h8;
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
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h08 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h0000000000000000000000000000317f) begin
    $display("FAIL cycle=8 op=120 tag=%h got=%h expected=0000000000000000000000000000317f valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h9;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h317f;
  io_in_bits_data_src_1 = 128'h75ff8c93;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h9;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h317f;
  io_in_bits_dataPipe_0_src_1 = 128'h75ff8c93;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h9;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h317f;
  io_in_bits_dataPipe_1_src_1 = 128'h75ff8c93;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h09 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ffbe12) begin
    $display("FAIL cycle=9 op=64 tag=%h got=%h expected=00000000000000000000000075ffbe12 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'ha;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h31783217eaa18fb6;
  io_in_bits_data_src_1 = 128'h854f66f94c36aacf;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'ha;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h31783217eaa18fb6;
  io_in_bits_dataPipe_0_src_1 = 128'h854f66f94c36aacf;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'ha;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h31783217eaa18fb6;
  io_in_bits_dataPipe_1_src_1 = 128'h854f66f94c36aacf;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h0a || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000000003a56) begin
    $display("FAIL cycle=10 op=120 tag=%h got=%h expected=00000000000000000000000000003a56 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'hb;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h3a56;
  io_in_bits_data_src_1 = 128'h75ffbe12;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'hb;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h3a56;
  io_in_bits_dataPipe_0_src_1 = 128'h75ffbe12;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'hb;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h3a56;
  io_in_bits_dataPipe_1_src_1 = 128'h75ffbe12;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h0b || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075fff868) begin
    $display("FAIL cycle=11 op=64 tag=%h got=%h expected=00000000000000000000000075fff868 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'hc;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h786da09fa3dba12b;
  io_in_bits_data_src_1 = 128'hc6eccf41b17c6c4f;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'hc;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h786da09fa3dba12b;
  io_in_bits_dataPipe_0_src_1 = 128'hc6eccf41b17c6c4f;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'hc;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h786da09fa3dba12b;
  io_in_bits_dataPipe_1_src_1 = 128'hc6eccf41b17c6c4f;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h0c || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffc603) begin
    $display("FAIL cycle=12 op=120 tag=%h got=%h expected=000000000000000000000000ffffc603 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'hd;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffffc603;
  io_in_bits_data_src_1 = 128'h75fff868;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'hd;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffffc603;
  io_in_bits_dataPipe_0_src_1 = 128'h75fff868;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'hd;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffffc603;
  io_in_bits_dataPipe_1_src_1 = 128'h75fff868;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h0d || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ffbe6b) begin
    $display("FAIL cycle=13 op=64 tag=%h got=%h expected=00000000000000000000000075ffbe6b valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'he;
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
  io_in_bits_ctrlPipe_0_pdest = 8'he;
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
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'he;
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
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h0e || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h0000000000000000000000000000035f) begin
    $display("FAIL cycle=14 op=120 tag=%h got=%h expected=0000000000000000000000000000035f valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'hf;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h35f;
  io_in_bits_data_src_1 = 128'h75ffbe6b;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'hf;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h35f;
  io_in_bits_dataPipe_0_src_1 = 128'h75ffbe6b;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'hf;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h35f;
  io_in_bits_dataPipe_1_src_1 = 128'h75ffbe6b;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h0f || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ffc1ca) begin
    $display("FAIL cycle=15 op=64 tag=%h got=%h expected=00000000000000000000000075ffc1ca valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h10;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hb21cdd1dc4f552e0;
  io_in_bits_data_src_1 = 128'h708230d0ac63e80c;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'h10;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hb21cdd1dc4f552e0;
  io_in_bits_dataPipe_0_src_1 = 128'h708230d0ac63e80c;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h10;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hb21cdd1dc4f552e0;
  io_in_bits_dataPipe_1_src_1 = 128'h708230d0ac63e80c;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h10 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffca57) begin
    $display("FAIL cycle=16 op=120 tag=%h got=%h expected=000000000000000000000000ffffca57 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h11;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffffca57;
  io_in_bits_data_src_1 = 128'h75ffc1ca;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h11;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffffca57;
  io_in_bits_dataPipe_0_src_1 = 128'h75ffc1ca;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h11;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffffca57;
  io_in_bits_dataPipe_1_src_1 = 128'h75ffc1ca;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h11 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ff8c21) begin
    $display("FAIL cycle=17 op=64 tag=%h got=%h expected=00000000000000000000000075ff8c21 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h12;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h53747ee7122209c2;
  io_in_bits_data_src_1 = 128'h9dfbbfd07a35c90b;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'h12;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h53747ee7122209c2;
  io_in_bits_dataPipe_0_src_1 = 128'h9dfbbfd07a35c90b;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h12;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h53747ee7122209c2;
  io_in_bits_dataPipe_1_src_1 = 128'h9dfbbfd07a35c90b;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h12 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000ffffcd5a) begin
    $display("FAIL cycle=18 op=120 tag=%h got=%h expected=000000000000000000000000ffffcd5a valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h13;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hffffcd5a;
  io_in_bits_data_src_1 = 128'h75ff8c21;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h13;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hffffcd5a;
  io_in_bits_dataPipe_0_src_1 = 128'h75ff8c21;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h13;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hffffcd5a;
  io_in_bits_dataPipe_1_src_1 = 128'h75ff8c21;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h13 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ff597b) begin
    $display("FAIL cycle=19 op=64 tag=%h got=%h expected=00000000000000000000000075ff597b valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h14;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hb76063c71b0ed449;
  io_in_bits_data_src_1 = 128'h80e8d2be27759c2a;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'h14;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hb76063c71b0ed449;
  io_in_bits_dataPipe_0_src_1 = 128'h80e8d2be27759c2a;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h14;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hb76063c71b0ed449;
  io_in_bits_dataPipe_1_src_1 = 128'h80e8d2be27759c2a;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h14 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000000004015) begin
    $display("FAIL cycle=20 op=120 tag=%h got=%h expected=00000000000000000000000000004015 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h15;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'h4015;
  io_in_bits_data_src_1 = 128'h75ff597b;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h15;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'h4015;
  io_in_bits_dataPipe_0_src_1 = 128'h75ff597b;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h15;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'h4015;
  io_in_bits_dataPipe_1_src_1 = 128'h75ff597b;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h15 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ff9990) begin
    $display("FAIL cycle=21 op=64 tag=%h got=%h expected=00000000000000000000000075ff9990 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h78;
  io_in_bits_ctrl_pdest = 8'h16;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h0;
  io_in_bits_ctrl_vpu_specVsew = 2'h0;
  io_in_bits_ctrl_vpu_veew = 2'h0;
  io_in_bits_ctrl_vpu_vl = 8'h8;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hcc54468014527c32;
  io_in_bits_data_src_1 = 128'hf6839ee4f73d3600;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h8;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_0_pdest = 8'h16;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hcc54468014527c32;
  io_in_bits_dataPipe_0_src_1 = 128'hf6839ee4f73d3600;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h8;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h78;
  io_in_bits_ctrlPipe_1_pdest = 8'h16;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h0;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h8;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hcc54468014527c32;
  io_in_bits_dataPipe_1_src_1 = 128'hf6839ee4f73d3600;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h8;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h16 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h000000000000000000000000fffff936) begin
    $display("FAIL cycle=22 op=120 tag=%h got=%h expected=000000000000000000000000fffff936 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  #1;
  io_in_valid = 1'h1;
  io_in_bits_ctrl_fuOpType = 9'h40;
  io_in_bits_ctrl_pdest = 8'h17;
  io_in_bits_ctrl_vecWen = 1'h1;
  io_in_bits_ctrl_vpu_vm = 1'h1;
  io_in_bits_ctrl_vpu_vsew = 2'h2;
  io_in_bits_ctrl_vpu_specVsew = 2'h2;
  io_in_bits_ctrl_vpu_veew = 2'h2;
  io_in_bits_ctrl_vpu_vl = 8'h1;
  io_in_bits_ctrl_vpu_lastUop = 1'h1;
  io_in_bits_ctrl_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrl_vpu_isDependOldVd = 1'h0;
  io_in_bits_data_src_0 = 128'hfffff936;
  io_in_bits_data_src_1 = 128'h75ff9990;
  io_in_bits_data_src_2 = 128'h0;
  io_in_bits_data_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_data_src_4 = 8'h1;
  io_in_bits_validPipe_0 = 1'h1;
  io_in_bits_ctrlPipe_0_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_0_pdest = 8'h17;
  io_in_bits_ctrlPipe_0_vecWen = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_0_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_0_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_0_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_0_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_0_src_0 = 128'hfffff936;
  io_in_bits_dataPipe_0_src_1 = 128'h75ff9990;
  io_in_bits_dataPipe_0_src_2 = 128'h0;
  io_in_bits_dataPipe_0_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_0_src_4 = 8'h1;
  #4;
  if (io_in_ready !== 1'b1) $fatal(1,"input not ready");
  clock=1; #0.001;
  io_in_bits_validPipe_1 = 1'h1;
  io_in_bits_ctrlPipe_1_fuOpType = 9'h40;
  io_in_bits_ctrlPipe_1_pdest = 8'h17;
  io_in_bits_ctrlPipe_1_vecWen = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vm = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_specVsew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_veew = 2'h2;
  io_in_bits_ctrlPipe_1_vpu_vl = 8'h1;
  io_in_bits_ctrlPipe_1_vpu_lastUop = 1'h1;
  io_in_bits_ctrlPipe_1_vpu_vmask = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_ctrlPipe_1_vpu_isDependOldVd = 1'h0;
  io_in_bits_dataPipe_1_src_0 = 128'hfffff936;
  io_in_bits_dataPipe_1_src_1 = 128'h75ff9990;
  io_in_bits_dataPipe_1_src_2 = 128'h0;
  io_in_bits_dataPipe_1_src_3 = 128'hffffffffffffffffffffffffffffffff;
  io_in_bits_dataPipe_1_src_4 = 8'h1;
  #1;
  if (io_out_valid !== 1'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1'b0 || io_out_bits_ctrl_pdest !== 8'h17 || (io_out_bits_res_data & 128'h000000000000000000000000ffffffff) !== 128'h00000000000000000000000075ff92c6) begin
    $display("FAIL cycle=23 op=64 tag=%h got=%h expected=00000000000000000000000075ff92c6 valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end
  count=count+1;
  #3.999; clock=0;
  if (count != 16) $fatal(1,"wrong cycle count");
  $display("MEASUREMENT END t_ps=%0t",$time);
  $display("WORKLOAD PASS stage3 dense operations=8 cycles=%0d",count);
  $finish;
end
endmodule
