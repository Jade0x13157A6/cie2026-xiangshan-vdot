# 第二阶段：VDOT 指令设计、RTL 实现与基础功能测试

**参赛队伍：山海核**　　**平台：XiangShan 昆明湖 V2**

## 2.1 指令语义与编码

`vdot.vv` 对 8 对有符号 INT8 操作数执行乘积求和，返回单个有符号 32-bit 点积：

```text
vdot.vv vd, vs2, vs1
sum = Σ(i=0..7) int8(vs2[i]) × int8(vs1[i])
vd[31:0] = sum; vd[127:32] = 0
```

当前 Dense 指令采用 `funct6=111001`、`vm=1`、`funct3=000`、`opcode=1010111`，示例机器码为 `0xe61101d7`，对应 `vdot.vv v3,v1,v2`。测试配置 `SEW=e8`、`LMUL=m1`、`VL=8`；不支持带掩码执行。指令编码、译码及执行逻辑分别实现在 Rocket Chip、XiangShan 和 NEMU 中，具体设计见 [VDOT 设计](DESIGN.md)。

在同一执行单元中还实现了 2:4 结构化稀疏点积指令（`VDOT_S24_VV`，`funct6=111010`，`vm=1`）。每组 4 个权重保留 2 个权重，并通过元数据记录其位置；输入包含 8 个激活值、8 个压缩权重和 4 组 4-bit 元数据。该操作返回两个有符号 32-bit 部分和，使用相同的八个 INT8 乘法器。稀疏指令的操作数布局及非法配置行为见 [稀疏运算设计](S24.md)。

## 2.2 微架构与数据通路

指令译码从 Rocket Chip 的 `Instructions.scala` 进入 XiangShan `VecDecoder.scala`，选中 `FuType.vialuF`，并由 Yunsuan 操作码区别 Dense VDOT 和稀疏 VDOT。执行模块为 `VIAluFix.scala`，保持现有单周期流水单元的有效信号、寄存器及写回接口。

```text
指令编码 → VecDecoder → VialuFixType → VIAluFix
                                         │
                  输入选择（Dense / 2:4 Sparse + FastSel）
                                         │
                       8 × signed INT8 乘法器
                                         │
                     19-bit CSA 分组压缩与求和
                                         │
                       流水线寄存器 / 结果选择
                                         │
                          写回结果 / 异常标志
```

FastSel 使用掩码位直接生成激活值选择信号，避免先计算二进制索引再使用动态向量选择器。两个模式共用乘法器、CSA 网络；稀疏模式的两个分组结果分别符号扩展到 32 位。对于不支持的 `SEW/LMUL`、稀疏模式 `VL/vstart` 或无效 2:4 掩码，执行逻辑产生非法指令异常。

完整 RTL 修改：[`patches/s24/xiangshan.patch`](../patches/s24/xiangshan.patch)；指令编码：[`rocket-chip.patch`](../patches/s24/rocket-chip.patch)；操作类型：[`yunsuan.patch`](../patches/s24/yunsuan.patch)。

## 2.3 正数、负数及边界值测试

测试在 XiangShan Verilator 仿真器中运行，用 C 参考点积计算期待值，读取指令写回的低 32 位并检查高 96 位清零。NEMU Difftest 同时开启。原始日志：[validation-difftest.log](../results/validation-difftest.log)。

| 测试类型 | 主要输入 | 参考结果 | RTL 结果 |
|---|---|---:|---:|
| 正数 | `[1..8]` × `[8..1]` | 120 | 120 |
| 负数 | `[-1]×8` × `[1..8]` | −36 | −36 |
| 最大值 | `[-128]×8` × `[-128]×8` | 131072 | 131072 |
| 最小值 | `[-128]×8` × `[127]×8` | −130048 | −130048 |

另有 8 组 Lane 映射测试和 64 组固定随机种子（`0x013157a6`）测试，**合计 76/76 PASS**，Difftest 启用并以 `HIT GOOD TRAP` 结束。测试源码：[vdot.c](../source/nexus-am/apps/vdot-jade/vdot.c)。

针对全零输入，独立程序 [`software/vdot-zero/`](../software/vdot-zero/) 分别测试全零左操作数和全零右操作数。**两组均通过（2/2 PASS）**；XiangShan–NEMU Difftest 已启用，仿真以 `HIT GOOD TRAP` 结束。运行日志：[zero-difftest.log](../results/stage2/zero-difftest.log)。全零测试独立于上述 76 组回归测试。

![VDOT 功能测试与全零边界测试输出](../results/stage2/vdot_functional_tests.png)

## 2.4 Sparse VDOT 功能验证

在 XiangShan Verilator 仿真器中运行 2:4 Sparse VDOT INT8 MLP 测试，并启用 NEMU Difftest。测试网络结构为 **64→32→10**，共包含 **32 个测试样本**。

| 验证项目 | 结果 |
|---|---|
| Specialized | VERIFY PASS |
| Pairwise-layer0 | VERIFY PASS |
| 测试样本 | 32 |
| 分类正确数 | 31/32 |
| Python INT8 参考模型 | MATCH |
| Layer 0 点积结果 | MATCH |
| 整体验证 | **S24-PAIRACC ALL PASS** |
| NEMU Difftest | Enabled |
| 仿真结束 | **HIT GOOD TRAP** |

两种计算模式均通过验证。`31/32` 表示分类正确数，不代表硬件计算错误。终端确认参考模型预测及 Layer 0 点积结果一致。

![Sparse VDOT 功能验证终端输出](../results/stage2/sparse_vdot_terminal.png)

上述截图展示了两种模式的 `VERIFY PASS`、整体 `ALL PASS` 及 `HIT GOOD TRAP`。性能测量结果另见 [第三阶段报告](STAGE3_REPORT.md)。

### 其他测试

Dense 归约结构的独立 RTL 回归完成 **100,005** 组测试；2:4 稀疏运算在 INT8 MLP 应用中取得 **32/32** 参考预测一致结果。详见 [结构比较](RESULTS.md) 与 [应用性能](STAGE3_REPORT.md)。

## 2.5 融合点积累加指令设计

在原有 Dense VDOT 和 2:4 Sparse VDOT 的基础上，新增 Dense VDOTACC 与 Sparse VDOTACC，将点积与后续累加合并为一条指令。保留原有两条点积指令的编码及写回格式。本节说明新增指令的编码、数据通路和功能验证；性能及 PPA 权衡见 [第三阶段报告](STAGE3_REPORT.md)。

### 2.5.1 指令编码与运算语义

四条指令使用项目本地实验性 OP-V 编码，`vm=1`、`funct3=000`、`opcode=1010111`。下表中的内部编号为 Yunsuan 操作类型编号，不是 ISA opcode。

| 指令（RTL 名称） | funct6 | 内部编号 | 运算结果 |
|---|---|---:|---|
| VDOT_VV | 111001 | 56 | 单路点积 |
| VDOT_S24_VV | 111010 | 57 | 双路点积 |
| VDOT_ACC_VV | 110010 | 59 | 单路累加 |
| VDOT_S24_ACC_VV | 111011 | 58 | 双路累加 |

取 `vd=v8, vs1=v1, vs2=v2`，两条新增指令的机器码分别为 `0xca208457` 和 `0xee208457`。Dense 模式计算八对有符号 INT8 的乘积之和 D；Sparse 模式沿用原有压缩权重和 2:4 元数据格式，产生两个独立的点积 S0、S1。

```text
Dense VDOTACC:
vd[31:0]   = (oldVd[31:0] + D) mod 2^32
vd[127:32] = 0

Sparse VDOTACC:
vd[31:0]   = (oldVd[31:0]  + S0) mod 2^32
vd[63:32]  = (oldVd[63:32] + S1) mod 2^32
vd[127:64] = 0
```

两条新增指令的合法配置为 SEW=8、LMUL=1、VL=8、vstart=0、vm=1；SparseACC 还要求每组四位元数据恰有两位置位。累加采用 32 位模运算，不饱和，两个稀疏输出通道之间不存在进位传播。

## 2.6 融合累加微架构与工程集成

### 2.6.1 共享算术数据通路

在 `VIAluFix.scala` 中复用原有 FastSel、八个有符号 INT8 乘法器及两组 19 位 CSA 归约网络。设两组归约结果为 G0、G1。Dense 模式将两组结果相加得到 D；Sparse 模式将 G0、G1 分别符号扩展为 32 位。新增低位共享累加器与稀疏高位累加器。非累加指令直接选择点积结果，ACC 指令选择累加结果。

```text
vs1 / vs2 → Dense / Sparse + FastSel
                    ↓
           8 × signed INT8 MUL
                    ↓
             19-bit CSA × 2
              ↓           ↓
             G0          G1
Dense: D = G0 + G1   Sparse: G0, G1
                    ↓
D 或 G0 → ADD32 ← oldVd[31:0]
     G1 → ADD32 ← oldVd[63:32]
                    ↓
点积 / 累加结果选择 → 流水寄存器 → 写回
```

低位加法器由 DenseACC 和 SparseACC 共享，高位加法器用于 SparseACC 的第二路结果。累加位于归约之后、结果寄存器之前，不增加乘法器数量或独立功能单元，继续使用原有 `vialuF` 接口。通过复用已有乘法器和归约网络，完成两条融合累加指令的扩展。PPA 对比及架构选型依据见第三阶段报告。

### 2.6.2 指令依赖与参考模型

融合累加指令同时读写目的寄存器。`DecodeUnit.scala` 为两条 ACC 指令显式建立旧目的寄存器的源操作数依赖，使旧 vd 在 tu/mu 和 ta/ma 策略下均作为累加输入；执行级通过既有 `oldVd` 数据接口取得累加初值。连续累加时，后续指令依赖前一条指令的写回结果。

| 修改位置 | 新增功能 |
|---|---|
| Instructions.scala | 指令编码 |
| VecDecoder.scala | 功能单元及操作类型选择 |
| DecodeUnit.scala | 旧 vd 依赖处理 |
| Yunsuan 操作类型 | 两条 ACC 内部操作码 |
| VIAluFix.scala | 共享累加路径与配置检查 |
| NEMU decode.h / vcompute.h | 解码及模 2^32 累加参考语义 |

NEMU 在写回前读取源操作数及旧目的值，与 RTL 的固定形状语义对应。新增指令仍使用 XiangShan–NEMU Difftest 验证。

## 2.7 新增指令功能与差分验证

### 2.7.1 Dense VDOTACC

测试程序 `vdot-acc-smoke` 使用 64 组输入，包括 2 组 INT8 极值组合及 62 组固定种子随机输入。在 tu/mu 和 ta/ma 两种策略下验证连续两次累加、INT32 回绕、高 96 位清零及原 Dense VDOT 的兼容性，并在 ta/ma 策略下分别检查 vd=vs1 和 vd=vs2 两种寄存器重叠情况。全部测试通过，Difftest 启用并以 `HIT GOOD TRAP` 结束。

![Dense VDOTACC 功能与差分验证](../results/stage2/denseacc_terminal.png)

### 2.7.2 Sparse VDOTACC

测试程序 `vdot-s24acc-smoke` 使用两个固定的稀疏点积结果 11 和 162，分别以 `0xfffffff8`、`0x7fffffa0` 为累加初值。在相同输入上连续执行两次 SparseACC 后，低 32 位结果为 `0x0000000e`，第二路 32 位结果（vd[63:32]）为 `0x800000e4`，其余 64 位清零。该样例覆盖双通道独立累加、回绕及符号位变化，同时检查原 Sparse VDOT 结果。在 vm=1 条件下，tu/mu 与 ta/ma 两种策略的测试均通过，Difftest 启用并以 `HIT GOOD TRAP` 结束。

![Sparse VDOTACC 功能与差分验证](../results/stage2/sparseacc_terminal.png)

### 2.7.3 验证覆盖范围

| 验证项目 | 测试对象及范围 | 结果 |
|---|---|---|
| 极值及随机输入 | DenseACC，64 组 | PASS |
| 双路独立累加 | SparseACC，固定双通道样例 | PASS |
| Tail/Mask 策略 | 两条 ACC，vm=1，tu/mu 与 ta/ma | PASS |
| 连续累加及 INT32 回绕 | 两条 ACC | PASS |
| 写回高位清零 | DenseACC 高 96 位；SparseACC 高 64 位 | PASS |
| 寄存器重叠 | DenseACC，ta/ma，vd=vs1 或 vd=vs2 | PASS |
| 原有点积指令回归 | Dense VDOT、Sparse VDOT | PASS |
| 差分验证及正常结束 | 两个 ACC 测试程序 | PASS |

完整运行日志：[DenseACC](../results/stage4/denseacc-smoke/vdot-acc-smoke.log)、[SparseACC](../results/stage4/denseacc-smoke/vdot-s24acc-smoke.log)。复现应用位于开发环境 `nexus-am/apps/vdot-acc-smoke/` 和 `nexus-am/apps/vdot-s24acc-smoke/`。

以上测试验证了两条融合累加指令在所列场景下的运算语义、寄存器依赖及写回行为。两个测试程序均通过 XiangShan 与 NEMU 差分验证，并以 `HIT GOOD TRAP` 正常结束。真实 FFN 的计算一致性、完整 Transformer 前向推理及性能评估见第三阶段报告。
