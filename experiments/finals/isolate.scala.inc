  // Shared ternary low lane. The high lane toggles only for sparse results.
  private val lowB = Mux(isSparseVdot, 0.U(32.W), sparseGroup1)
  private val lowC = Mux(isDenseVdotAcc || isSparseVdotAcc, oldVd(31, 0), 0.U(32.W))
  private val lowSum = sparseGroup0 ^ lowB ^ lowC
  private val lowCarry = ((sparseGroup0 & lowB) | (sparseGroup0 & lowC) | (lowB & lowC)) << 1
  private val low = lowSum + lowCarry(31, 0)
  private val high = Mux(isSparseVdot, sparseGroup1, 0.U(32.W)) +
    Mux(isSparseVdotAcc, oldVd(63, 32), 0.U(32.W))
  private val vdotResult = Cat(0.U((dataWidth - 32).W), low)
  private val sparseResult = Cat(0.U((dataWidth - 64).W), high, low)

