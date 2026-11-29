package xiangshan.backend.fu.wrapper

import org.chipsalliance.cde.config.Parameters
import chisel3.{VecInit, _}
import chisel3.util._
import chisel3.util.experimental.decode.{QMCMinimizer, TruthTable, decoder}
import utility.{DelayN, XSError}
import xiangshan.XSCoreParamsKey
import xiangshan.backend.fu.vector.Bundles.{VConfig, VSew}
import xiangshan.backend.fu.vector.{Mgu, Mgtu, VecPipedFuncUnit}
import xiangshan.backend.fu.vector.Utils.VecDataToMaskDataVec
import xiangshan.backend.fu.vector.utils.VecDataSplitModule
import xiangshan.backend.fu.{FuConfig, FuType}
import xiangshan.ExceptionNO
import yunsuan.{OpType, VialuFixType}
import yunsuan.vector.alu.{VIntFixpAlu64b, VIntFixpDecode, VIntFixpTable}
import yunsuan.encoding.{VdType, Vs1IntType, Vs2IntType}
import yunsuan.encoding.Opcode.VialuOpcode
import yunsuan.vector.SewOH

class VIAluSrcTypeIO extends Bundle {
  val in = Input(new Bundle {
    val fuOpType: UInt = OpType()
    val vsew: UInt = VSew()
    val isReverse: Bool = Bool() // vrsub, vrdiv
    val isExt: Bool = Bool()
    val isDstMask: Bool = Bool() // vvm, vvvm, mmm
    val isMove: Bool = Bool() // vmv.s.x, vmv.v.v, vmv.v.x, vmv.v.i
  })
  val out = Output(new Bundle {
    val vs1Type: UInt = Vs1IntType()
    val vs2Type: UInt = Vs2IntType()
    val vdType: UInt = VdType()
    val illegal: Bool = Bool()
    val isVextF2: Bool = Bool()
    val isVextF4: Bool = Bool()
    val isVextF8: Bool = Bool()
  })
}

class VIAluSrcTypeModule extends Module {
  val io: VIAluSrcTypeIO = IO(new VIAluSrcTypeIO)

  private val vsew = io.in.vsew
  private val isExt = io.in.isExt
  private val isDstMask = io.in.isDstMask

  private val opcode = VialuFixType.getOpcode(io.in.fuOpType)
  private val isSign = VialuFixType.isSigned(io.in.fuOpType)
  private val format = VialuFixType.getFormat(io.in.fuOpType)

  private val vsewX2 = vsew + 1.U
  private val vsewF2 = vsew - 1.U
  private val vsewF4 = vsew - 2.U
  private val vsewF8 = vsew - 3.U

  private val isAddSub = opcode === VialuOpcode.vadd || opcode === VialuOpcode.vsub
  private val isShiftRight = Seq(VialuOpcode.vsrl, VialuOpcode.vsra, VialuOpcode.vssrl, VialuOpcode.vssra).map(fmt => fmt === format).reduce(_ || _)
  private val isVext = opcode === VialuOpcode.vext

  private val isWiden = isAddSub && Seq(VialuFixType.FMT.VVW, VialuFixType.FMT.WVW).map(fmt => fmt === format).reduce(_ || _)
  private val isNarrow = isShiftRight && format === VialuFixType.FMT.WVV
  private val isVextF2 = isVext && format === VialuFixType.FMT.VF2
  private val isVextF4 = isVext && format === VialuFixType.FMT.VF4
  private val isVextF8 = isVext && format === VialuFixType.FMT.VF8

  // check illegal
  private val widenIllegal = isWiden && vsewX2 === VSew.e8
  private val narrowIllegal = isNarrow && vsewF2 === VSew.e64
  private val vextIllegal = (isVextF2 && (vsewF2 === VSew.e64)) ||
    (isVextF4 && (vsewF4 === VSew.e64)) ||
    (isVextF8 && (vsewF8 === VSew.e64))
  // Todo: use it
  private val illegal = widenIllegal || narrowIllegal || vextIllegal

  private val intType = Cat(0.U(1.W), isSign)

  private class Vs2Vs1VdSew extends Bundle {
    val vs2 = VSew()
    val vs1 = VSew()
    val vd = VSew()
  }

  private class Vs2Vs1VdType extends Bundle {
    val vs2 = Vs2IntType()
    val vs1 = Vs1IntType()
    val vd = VdType()
  }

  private val addSubSews = Mux1H(Seq(
    (format === VialuFixType.FMT.VVV) -> Cat(vsew, vsew, vsew),
    (format === VialuFixType.FMT.VVW) -> Cat(vsew, vsew, vsewX2),
    (format === VialuFixType.FMT.WVW) -> Cat(vsewX2, vsew, vsewX2),
    (format === VialuFixType.FMT.WVV) -> Cat(vsewX2, vsew, vsew),
  )).asTypeOf(new Vs2Vs1VdSew)

  private val vextSews = Mux1H(Seq(
    (format === VialuFixType.FMT.VF2) -> Cat(vsewF2, vsewF2, vsew),
    (format === VialuFixType.FMT.VF4) -> Cat(vsewF4, vsewF4, vsew),
    (format === VialuFixType.FMT.VF8) -> Cat(vsewF8, vsewF8, vsew),
  )).asTypeOf(new Vs2Vs1VdSew)

  private val maskTypes = Mux1H(Seq(
    (format === VialuFixType.FMT.VVM) -> Cat(Cat(intType, vsew), Cat(intType, vsew), VdType.mask),
    (format === VialuFixType.FMT.VVMM) -> Cat(Cat(intType, vsew), Cat(intType, vsew), VdType.mask),
    (format === VialuFixType.FMT.MMM) -> Cat(Vs2IntType.mask, Vs1IntType.mask, VdType.mask),
  )).asTypeOf(new Vs2Vs1VdType)

  private val vs2Type = Mux1H(Seq(
    isDstMask -> maskTypes.vs2,
    isExt -> Cat(intType, vextSews.vs2),
    (!isExt && !isDstMask) -> Cat(intType, addSubSews.vs2),
  ))
  private val vs1Type = Mux1H(Seq(
    isDstMask -> maskTypes.vs1,
    isExt -> Cat(intType, vextSews.vs1),
    (!isExt && !isDstMask) -> Cat(intType, addSubSews.vs1),
  ))
  private val vdType = Mux1H(Seq(
    isDstMask -> maskTypes.vd,
    isExt -> Cat(intType, vextSews.vd),
    (!isExt && !isDstMask) -> Cat(intType, addSubSews.vd),
  ))

  io.out.vs2Type := vs2Type
  io.out.vs1Type := vs1Type
  io.out.vdType := vdType
  io.out.illegal := illegal
  io.out.isVextF2 := isVextF2
  io.out.isVextF4 := isVextF4
  io.out.isVextF8 := isVextF8
}

class VIAluFix(cfg: FuConfig)(implicit p: Parameters) extends VecPipedFuncUnit(cfg) {
  XSError(io.in.valid && io.in.bits.ctrl.fuOpType === VialuFixType.dummy, "VialuF OpType not supported")

  // config params
  private val dataWidth = cfg.destDataBits
  private val dataWidthOfDataModule = 64
  private val numVecModule = dataWidth / dataWidthOfDataModule

  // modules
  private val typeMod = Module(new VIAluSrcTypeModule)
  private val vs2Split = Module(new VecDataSplitModule(dataWidth, dataWidthOfDataModule))
  private val vs1Split = Module(new VecDataSplitModule(dataWidth, dataWidthOfDataModule))
  private val oldVdSplit = Module(new VecDataSplitModule(dataWidth, dataWidthOfDataModule))
  private val vIntFixpAlus = Seq.fill(numVecModule)(Module(new VIntFixpAlu64b))
  private val mgu = Module(new Mgu(dataWidth))
  private val mgtu = Module(new Mgtu(dataWidth))

  /**
   * [[typeMod]]'s in connection
   */
  typeMod.io.in.fuOpType := fuOpType
  typeMod.io.in.vsew := vsew
  typeMod.io.in.isReverse := isReverse
  typeMod.io.in.isExt := isExt
  typeMod.io.in.isDstMask := vecCtrl.isDstMask
  typeMod.io.in.isMove := isMove

  private val vs2GroupedVec32b: Vec[UInt] = VecInit(vs2Split.io.outVec32b.zipWithIndex.groupBy(_._2 % 2).map(x => x._1 -> x._2.map(_._1)).values.map(x => Cat(x.reverse)).toSeq)
  private val vs2GroupedVec16b: Vec[UInt] = VecInit(vs2Split.io.outVec16b.zipWithIndex.groupBy(_._2 % 2).map(x => x._1 -> x._2.map(_._1)).values.map(x => Cat(x.reverse)).toSeq)
  private val vs2GroupedVec8b : Vec[UInt] = VecInit(vs2Split.io.outVec8b .zipWithIndex.groupBy(_._2 % 2).map(x => x._1 -> x._2.map(_._1)).values.map(x => Cat(x.reverse)).toSeq)
  private val vs1GroupedVec32b: Vec[UInt] = VecInit(vs1Split.io.outVec32b.zipWithIndex.groupBy(_._2 % 2).map(x => x._1 -> x._2.map(_._1)).values.map(x => Cat(x.reverse)).toSeq)
  private val vs1GroupedVec16b: Vec[UInt] = VecInit(vs1Split.io.outVec16b.zipWithIndex.groupBy(_._2 % 2).map(x => x._1 -> x._2.map(_._1)).values.map(x => Cat(x.reverse)).toSeq)
  private val vs1GroupedVec8b : Vec[UInt] = VecInit(vs1Split.io.outVec8b .zipWithIndex.groupBy(_._2 % 2).map(x => x._1 -> x._2.map(_._1)).values.map(x => Cat(x.reverse)).toSeq)

  /**
   * In connection of [[vs2Split]], [[vs1Split]] and [[oldVdSplit]]
   */
  vs2Split.io.inVecData := vs2
  vs1Split.io.inVecData := vs1
  oldVdSplit.io.inVecData := oldVd

  /**
   * [[vIntFixpAlus]]'s in connection
   */
  private val opcode = VialuFixType.getOpcode(inCtrl.fuOpType).asTypeOf(vIntFixpAlus.head.io.opcode)
  private val vs1Type = typeMod.io.out.vs1Type
  private val vs2Type = typeMod.io.out.vs2Type
  private val vdType = typeMod.io.out.vdType
  private val isVextF2 = typeMod.io.out.isVextF2
  private val isVextF4 = typeMod.io.out.isVextF4
  private val isVextF8 = typeMod.io.out.isVextF8

  private val truthTable = TruthTable(VIntFixpTable.table, VIntFixpTable.default)
  private val decoderOut = decoder(QMCMinimizer, Cat(opcode.op), truthTable)
  private val vIntFixpDecode = decoderOut.asTypeOf(new VIntFixpDecode)
  private val isFixp = Mux(vIntFixpDecode.misc, opcode.isScalingShift, opcode.isSatAdd || opcode.isAvgAdd)
  private val widen = opcode.isAddSub && vs1Type(1, 0) =/= vdType(1, 0)
  private val widen_vs2 = widen && vs2Type(1, 0) =/= vdType(1, 0)
  private val eewVs1 = SewOH(vs1Type(1, 0))
  private val eewVd = SewOH(vdType(1, 0))
  private val isVwsll = opcode.isVwsll

  /*
   * Dense VDOT8 and 2:4 Sparse VDOT share exactly eight signed INT8 multipliers.
   * Sparse operand contract:
   *   vs1[63:0]   = eight activations
   *   vs2[63:0]   = eight packed nonzero weights (four 2-weight groups)
   *   vs2[79:64]  = four 4-bit 2:4 masks, LSB nibble first
   *   vd[31:0]    = output channel 0, sign-extended from 19 bits
   *   vd[63:32]   = output channel 1, sign-extended from 19 bits
   *   vd[127:64]  = zero
   * Dense VDOT8 remains bit-exact with the existing implementation.
   */
  private val isDenseVdotAcc = fuOpType === VialuFixType.vdotacc_vv
  private val isVdot = (fuOpType === VialuFixType.vdot_vv) || isDenseVdotAcc
  private val isSparseVdotAcc = fuOpType === VialuFixType.vdots24acc_vv
  private val isSparseVdot = (fuOpType === VialuFixType.vdots24_vv) || isSparseVdotAcc
  private val vdotWidth = 19

  private val sparseMasks = Seq.tabulate(4)(g => vs2(64 + 4 * g + 3, 64 + 4 * g))
  private val sparseInvalidMask = sparseMasks.map(m => PopCount(m) =/= 2.U).reduce(_ || _)

  // Index order is ascending within each four-element weight block.
  private def firstIndex(m: UInt): UInt = MuxLookup(m, 0.U(2.W))(Seq(
    "b0011".U -> 0.U(2.W), "b0101".U -> 0.U(2.W), "b1001".U -> 0.U(2.W),
    "b0110".U -> 1.U(2.W), "b1010".U -> 1.U(2.W), "b1100".U -> 2.U(2.W)
  ))
  private def secondIndex(m: UInt): UInt = MuxLookup(m, 0.U(2.W))(Seq(
    "b0011".U -> 1.U(2.W), "b0101".U -> 2.U(2.W), "b0110".U -> 2.U(2.W),
    "b1001".U -> 3.U(2.W), "b1010".U -> 3.U(2.W), "b1100".U -> 3.U(2.W)
  ))

  // Input multiplexers precede multiplication, allowing Yosys/DC to share
  // the original eight multipliers between both modes.
  private val vdotProducts = Seq.tabulate(8) { i =>
    val group = i / 2
    val base = (group % 2) * 4
    // For valid 2:4 masks, select the lowest/highest set position directly.
    // This removes binary-index encoding followed by dynamic Vec selection.
    val m = sparseMasks(group)
    val select = if ((i % 2) == 0) {
      Seq(m(0), m(1) && !m(0), m(2) && !(m(0) || m(1)), false.B)
    } else {
      Seq(false.B, m(0) && m(1), m(2) && (m(0) || m(1)), m(3))
    }
    val aSparse = (0 until 4).map { j =>
      val lane = vs1(8 * (base + j) + 7, 8 * (base + j))
      lane & Fill(8, select(j))
    }.reduce(_ | _)
    val aDense = vs1(8 * i + 7, 8 * i)
    Mux(isSparseVdot, aSparse, aDense).asSInt * vs2(8 * i + 7, 8 * i).asSInt
  }

  private def csa3(a: UInt, b: UInt, c: UInt): (UInt, UInt) = {
    val sum = a ^ b ^ c
    val carry = ((a & b) | (a & c) | (b & c)) << 1
    (sum(vdotWidth - 1, 0), carry(vdotWidth - 1, 0))
  }

  private val operands = vdotProducts.map { p =>
    val bits = p.asUInt
    Cat(Fill(vdotWidth - p.getWidth, bits(p.getWidth - 1)), bits)
  }

  private def reduce4(x: Seq[UInt]): UInt = {
    val (s0, c0) = csa3(x(0), x(1), x(2))
    val (s1, c1) = csa3(s0, c0, x(3))
    (s1 + c1)(vdotWidth - 1, 0)
  }

  private val group0 = reduce4(operands.take(4))
  private val group1 = reduce4(operands.drop(4))
  private val vdotSum = (group0 + group1)(vdotWidth - 1, 0).asSInt
  private val vdotSum32 = Wire(SInt(32.W))
  vdotSum32 := vdotSum

  // Sparse mode emits two independent signed 32-bit partial sums.
  private val sparseGroup0 = Cat(Fill(32 - vdotWidth, group0(vdotWidth - 1)), group0)
  private val sparseGroup1 = Cat(Fill(32 - vdotWidth, group1(vdotWidth - 1)), group1)
  // ACC uses two independent modulo-2^32 sums, not one 64-bit addition.
  // Share the low-lane accumulator between dense and sparse modes.
  // Hybrid-width CSA: resolve the signed 19-bit groups before extending.
  // Dense ACC uses both groups; sparse ACC uses the low group only.
  private val accGroup1 = Mux(isSparseVdot, 0.U(32.W), sparseGroup1)
  private val accSum0 = sparseGroup0 ^ accGroup1 ^ oldVd(31, 0)
  private val accCarry0 = ((sparseGroup0 & accGroup1) |
    (sparseGroup0 & oldVd(31, 0)) | (accGroup1 & oldVd(31, 0))) << 1
  private val sparseAcc0 = (accSum0 + accCarry0(31, 0))(31, 0)
  private val vdotResult = Cat(0.U((dataWidth - 32).W),
    Mux(isDenseVdotAcc, sparseAcc0, vdotSum32.asUInt))
  private val sparseAcc1 = (sparseGroup1 + oldVd(63, 32))(31, 0)
  private val sparseResult = Cat(0.U((dataWidth - 64).W),
    Mux(isSparseVdotAcc, sparseAcc1, sparseGroup1),
    Mux(isSparseVdotAcc, sparseAcc0, sparseGroup0))

  private val outIsVdot = RegEnable(isVdot, io.in.valid)
  private val outIsDenseVdotAcc = RegEnable(isDenseVdotAcc, io.in.valid)
  private val outIsSparseVdot = RegEnable(isSparseVdot, io.in.valid)
  private val outVdotResult = RegEnable(vdotResult, io.in.valid)
  private val outSparseResult = RegEnable(sparseResult, io.in.valid)
  private val outSparseInvalidMask = RegEnable(sparseInvalidMask, io.in.valid)

  // Extension instructions
  private val vf2 = isVextF2
  private val vf4 = isVextF4
  private val vf8 = isVextF8

  private val vs1VecUsed: Vec[UInt] = Wire(Vec(numVecModule, UInt(64.W)))
  private val vs2VecUsed: Vec[UInt] = Wire(Vec(numVecModule, UInt(64.W)))
  private val isVwsllEewVdIs64 = isVwsll && eewVd.is64
  private val isVwsllEewVdIs32 = isVwsll && eewVd.is32
  private val isVwsllEewVdIs16 = isVwsll && eewVd.is16
  when(widen || isNarrow || isVwsllEewVdIs64) {
    vs1VecUsed := vs1GroupedVec32b
  }.elsewhen(isVwsllEewVdIs32) {
    vs1VecUsed := vs1GroupedVec16b
  }.elsewhen(isVwsllEewVdIs16) {
    vs1VecUsed := vs1GroupedVec8b
  }.otherwise {
    vs1VecUsed := vs1Split.io.outVec64b
  }
  when(vf2 || isVwsllEewVdIs64) {
    vs2VecUsed := vs2GroupedVec32b
  }.elsewhen(vf4 || isVwsllEewVdIs32) {
    vs2VecUsed := vs2GroupedVec16b
  }.elsewhen(vf8 || isVwsllEewVdIs16) {
    vs2VecUsed := vs2GroupedVec8b
  }.otherwise {
    vs2VecUsed := vs2Split.io.outVec64b
  }

  private val vs2Adder = Mux(widen_vs2, vs2GroupedVec32b, vs2Split.io.outVec64b)

  // mask
  private val maskDataVec: Vec[UInt] = VecDataToMaskDataVec(srcMask, vsew)
  private val maskIdx = Mux(isNarrow, (vuopIdx >> 1.U).asUInt, vuopIdx)
  private val eewVd_is_1b = vdType === VdType.mask
  private val maskUsed = splitMask(maskDataVec(maskIdx), Mux(eewVd_is_1b, eewVs1, eewVd))

  private val oldVdUsed = splitMask(VecDataToMaskDataVec(oldVd, vs1Type(1, 0))(vuopIdx), eewVs1)

  vIntFixpAlus.zipWithIndex.foreach {
    case (mod, i) =>
      mod.io.fire := io.in.valid
      mod.io.opcode := opcode

      mod.io.info.vm := vm
      mod.io.info.ma := vma
      mod.io.info.ta := vta
      mod.io.info.vlmul := vlmul
      mod.io.info.vl := vl
      mod.io.info.vstart := vstart
      mod.io.info.uopIdx := vuopIdx
      mod.io.info.vxrm := vxrm

      mod.io.srcType(0) := vs2Type
      mod.io.srcType(1) := vs1Type
      mod.io.vdType := vdType
      mod.io.narrow := isNarrow
      mod.io.isSub := vIntFixpDecode.sub
      mod.io.isMisc := vIntFixpDecode.misc
      mod.io.isFixp := isFixp
      mod.io.widen := widen
      mod.io.widen_vs2 := widen_vs2
      mod.io.vs1 := vs1VecUsed(i)
      mod.io.vs2_adder := vs2Adder(i)
      mod.io.vs2_misc := vs2VecUsed(i)
      mod.io.vmask := maskUsed(i)
      mod.io.oldVd := oldVdUsed(i)
  }

  /**
   * [[mgu]]'s in connection
   */
  private val outIsVwsll = RegEnable(isVwsll, io.in.valid)
  private val outIsVwsllEewVdIs64 = RegEnable(isVwsllEewVdIs64, io.in.valid)
  private val outIsVwsllEewVdIs32 = RegEnable(isVwsllEewVdIs32, io.in.valid)
  private val outIsVwsllEewVdIs16 = RegEnable(isVwsllEewVdIs16, io.in.valid)
  //private val outEewVs1 = DelayN(eewVs1, latency)
  private val outEewVs1 = SNReg(eewVs1, latency)

  private val outVdTmp = Cat(vIntFixpAlus.reverse.map(_.io.vd))
  private val outVd = Mux1H(Seq(
    (outIsVwsllEewVdIs64 || !outIsVwsll) -> outVdTmp,
    outIsVwsllEewVdIs32 -> Cat(outVdTmp(127,  96), outVdTmp(63, 32), outVdTmp( 95, 64), outVdTmp(31,  0)),
    outIsVwsllEewVdIs16 -> Cat(outVdTmp(127, 112), outVdTmp(63, 48), outVdTmp(111, 96), outVdTmp(47, 32), outVdTmp(95, 80), outVdTmp(31, 16), outVdTmp(79, 64), outVdTmp(15,0)),
  ))
  private val outCmp = Mux1H(outEewVs1.oneHot, Seq(8, 4, 2, 1).map(
    k => Cat(vIntFixpAlus.reverse.map(_.io.cmpOut(k - 1, 0)))))
  private val outNarrow = Cat(vIntFixpAlus.reverse.map(_.io.narrowVd))
  private val outOpcode = VialuFixType.getOpcode(outCtrl.fuOpType).asTypeOf(vIntFixpAlus.head.io.opcode)

  private val numBytes = dataWidth / 8
  private val maxMaskIdx = numBytes
  private val maxVdIdx = 8
  private val elementsInOneUop = Mux1H(outEewVs1.oneHot, Seq(1, 2, 4, 8).map(k => (numBytes / k).U(5.W)))
  private val vdIdx = outVecCtrl.vuopIdx(2, 0)
  private val elementsComputed = Mux1H(Seq.tabulate(maxVdIdx)(i => (vdIdx === i.U) -> (elementsInOneUop * i.U)))
  val outCmpWithTail = Wire(Vec(maxMaskIdx, UInt(1.W)))
  // set the bits in vd to 1 if the index is larger than vl and vta is true
  for (i <- 0 until maxMaskIdx) {
    when(elementsComputed +& i.U >= outVl) {
      // always operate under a tail-agnostic policy
      outCmpWithTail(i) := 1.U
    }.otherwise {
      outCmpWithTail(i) := outCmp(i)
    }
  }

  /* insts whose mask is not used to generate 'agnosticEn' and 'activeEn' in mgu:
   * vadc, vmadc...
   * vmerge
   */
  private val needNoMask = VialuFixType.needNoMask(outCtrl.fuOpType)
  private val maskToMgu = Mux(needNoMask, allMaskTrue, outSrcMask)

  private val outFormat = VialuFixType.getFormat(outCtrl.fuOpType)
  private val outWiden = (outFormat === VialuFixType.FMT.VVW | outFormat === VialuFixType.FMT.WVW) & !outVecCtrl.isExt & !outVecCtrl.isDstMask
  private val narrow = outVecCtrl.isNarrow
  private val dstMask = outVecCtrl.isDstMask
  private val outVxsat = Mux(narrow, Cat(vIntFixpAlus.reverse.map(_.io.vxsat(3, 0))), Cat(vIntFixpAlus.reverse.map(_.io.vxsat)))

  // the result of narrow inst which needs concat
  private val narrowNeedCat = outVecCtrl.vuopIdx(0).asBool && narrow
  private val outNarrowVd = Mux(narrowNeedCat, Cat(outNarrow, outOldVd(dataWidth / 2 - 1, 0)), Cat(outOldVd(dataWidth - 1, dataWidth / 2), outNarrow))
  private val outVxsatReal = Mux(narrowNeedCat, Cat(outVxsat(numBytes / 2 - 1, 0), 0.U((numBytes / 2).W)), outVxsat)

  private val outEew = Mux(outWiden, outVecCtrl.vsew + 1.U, outVecCtrl.vsew)

  /*
   * vl of vmv.x.s is 1
   */
  private val outIsVmvsx = outOpcode.isVmvsx

  /*
   * when vstart >= vl, no need to update vd, the old value should be kept
   */
  private val outVstartGeVl = outVstart >= outVl

  mgu.io.in.vd := MuxCase(outVd, Seq(
    narrow -> outNarrowVd,
    dstMask -> outCmpWithTail.asUInt,
  ))
  mgu.io.in.oldVd := outOldVd
  mgu.io.in.mask := maskToMgu
  mgu.io.in.info.ta := outVecCtrl.vta
  mgu.io.in.info.ma := outVecCtrl.vma
  mgu.io.in.info.vl := Mux(outIsVmvsx, 1.U, outVl)
  mgu.io.in.info.vlmul := outVecCtrl.vlmul
  mgu.io.in.info.valid := validVec.last
  mgu.io.in.info.vstart := outVecCtrl.vstart
  mgu.io.in.info.eew := outEew
  mgu.io.in.info.vsew := outVecCtrl.vsew
  mgu.io.in.info.vdIdx := outVecCtrl.vuopIdx
  mgu.io.in.info.narrow := narrow
  mgu.io.in.info.dstMask := dstMask
  mgu.io.in.isIndexedVls := false.B

  /**
   * [[mgtu]]'s in connection, for vmask instructions
   */
  mgtu.io.in.vd := Mux(dstMask && !outVecCtrl.isOpMask, mgu.io.out.vd, outVd)
  mgtu.io.in.vl := outVl

  private val normalResult =
    Mux(dstMask, mgtu.io.out.vd, mgu.io.out.vd)

  // Preserve original dense VDOT illegal behavior; sparse mode additionally
  // requires VL=8, vstart=0 and four valid 2:4 metadata nibbles.
  private val vdotIllegal = outIsVdot && (
    outVecCtrl.vsew =/= VSew.e8 || outVecCtrl.vlmul =/= 0.U
  )
  private val denseAccIllegal = outIsDenseVdotAcc && (
    outVecCtrl.vsew =/= VSew.e8 || outVecCtrl.vlmul =/= 0.U ||
    outVl =/= 8.U || outVstart =/= 0.U
  )
  private val sparseIllegal = outIsSparseVdot && (
    outVecCtrl.vsew =/= VSew.e8 || outVecCtrl.vlmul =/= 0.U ||
    outVl =/= 8.U || outVstart =/= 0.U || outSparseInvalidMask
  )

  io.out.bits.res.data :=
    Mux(outIsSparseVdot, outSparseResult,
      Mux(outVstartGeVl, outOldVd,
        Mux(outIsVdot, outVdotResult, normalResult)))

  io.out.bits.res.vxsat.get :=
    Mux(outIsVdot || outIsSparseVdot, false.B,
      Mux(outVstartGeVl, false.B,
        (outVxsatReal & mgu.io.out.active).orR))

  io.out.bits.ctrl.exceptionVec.get(ExceptionNO.illegalInstr) :=
    ((mgu.io.out.illegal || vdotIllegal) && !outVstartGeVl) || sparseIllegal || denseAccIllegal

  // util function
  def splitMask(maskIn: UInt, sew: SewOH): Vec[UInt] = {
    val maskWidth = maskIn.getWidth
    val result = Wire(Vec(maskWidth / 8, UInt(8.W)))
    for ((resultData, i) <- result.zipWithIndex) {
      resultData := Mux1H(Seq(
        sew.is8 -> maskIn(i * 8 + 7, i * 8),
        sew.is16 -> Cat(0.U((8 - 4).W), maskIn(i * 4 + 3, i * 4)),
        sew.is32 -> Cat(0.U((8 - 2).W), maskIn(i * 2 + 1, i * 2)),
        sew.is64 -> Cat(0.U((8 - 1).W), maskIn(i)),
      ))
    }
    result
  }

}