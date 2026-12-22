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

基础八乘 RTL 修改：[`patches/s24/xiangshan.patch`](../patches/s24/xiangshan.patch)；指令编码：[`rocket-chip.patch`](../patches/s24/rocket-chip.patch)；操作类型：[`yunsuan.patch`](../patches/s24/yunsuan.patch)。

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

部署的五条指令使用项目本地实验性 OP-V 编码，`vm=1`、`funct3=000`、`opcode=1010111`。下表中的内部编号为 Yunsuan 操作类型编号，不是 ISA opcode。

| 指令（RTL 名称） | funct6 | 内部编号 | 运算结果 |
|---|---|---:|---|
| VDOT_VV | 111001 | 56 | 单路点积 |
| VDOT_S24_VV | 111010 | 57 | 双路点积 |
| VDOT_ACC_VV | 110010 | 59 | 单路累加 |
| VDOT_S24_ACC_VV | 111011 | 58 | 双路累加 |
| VDOT2_ACC_VV | 110011 | 60 | 共享激活的双路稠密累加 |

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

### 2.5.2 双行稠密融合累加

GEMV 中相邻两行使用同一段激活。`VDOT2ACC.VV vd, vs2, vs1` 以 `vs1` 低八字节提供激活 x，`vs2` 的低、高八字节分别提供两行权重。字节 0 在最低位。匹配值为 `0xce000057`，掩码为 `0xfe00707f`。VL=8 表示每行的点积长度，两行共执行 16 次有符号乘法。

```text
r = 0, 1
D[r] = Σ(i=0..7) int8(vs1[i]) × int8(vs2[8r+i])
vd[32r+31:32r] = (oldVd[32r+31:32r] + D[r]) mod 2^32
vd[127:64] = 0
```

双八与 DenseACC 使用相同的合法配置。两个字各自回绕，例如低字从 0xffffffff 加 1 得到 0 时，高字只受第二行点积影响。两条稀疏操作也要求 VL=8、vstart=0。基础 Dense VDOT 在合法 e8、m1、vm=1 下保留单独规则，vstart ≥ vl 时保持旧 vd，否则计算固定八项。非法配置优先于保持旧值的判断。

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

在八乘实现中，低位加法器由 DenseACC 和 SparseACC 共享，高位加法器用于 SparseACC 的第二路结果。累加位于归约之后、结果寄存器之前，不增加乘法器数量或独立功能单元，继续使用原有 `vialuF` 接口。通过复用已有乘法器和归约网络，完成两条融合累加指令的扩展。PPA 对比及架构选型依据见第三阶段报告。

双八沿用低路八乘及归约网络，新增一组八乘和归约逻辑。高路权重只在双八模式放行，第二行点积复用原 SparseACC 的高字加法器。每组八项和的最大值为 8 × (−128)² = 131,072，需 19 位有符号表示。两组分别符号扩展后累加，沿用原写回端口。

![双八元素融合累加数据通路](../results/stage2/figures/vdot2acc_datapath.png)

### 2.6.2 指令依赖与参考模型

融合累加指令同时读写目的寄存器。`DecodeUnit.scala` 为三条 ACC 指令显式建立旧目的寄存器的源操作数依赖，使旧 vd 在 tu/mu 和 ta/ma 策略下均作为累加输入；执行级通过既有 `oldVd` 数据接口取得累加初值。连续累加时，后续指令依赖前一条指令的写回结果。

| 修改位置 | 新增功能 |
|---|---|
| Instructions.scala | 指令编码 |
| VecDecoder.scala | 功能单元及操作类型选择 |
| DecodeUnit.scala | 旧 vd 依赖处理 |
| Yunsuan 操作类型 | 三条 ACC 内部操作码 |
| VIAluFix.scala | 共享累加路径与配置检查 |
| NEMU decode.h / vcompute.h | 解码及模 2^32 累加参考语义 |

NEMU 在写回前读取源操作数及旧目的值，与 RTL 的固定形状语义对应。新增指令仍使用 XiangShan–NEMU Difftest 验证。

[双八补丁](../experiments/finals/round5/patches/dual/)同步实现硬件译码、执行和 NEMU 参考。NEMU 先保存旧 vd 的两个字并读完两源，再按字节写回整个寄存器，允许 vd 与任一源重叠。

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

## 2.8 扩展回归与异常边界

从整核生成的 VIAluFix 中提取点积寄存逻辑和非法指令信号，按四种模式交替输入，使用独立的逐位掩码扫描与整数乘加参考模型检查结果。随机种子为 20261219。对非法掩码只检查异常信号，目的寄存器保持行为另在指令级检查。

| 验证层次 | 覆盖范围 | 结果 |
|---|---|---|
| 独立 RTL | 合法算术随机 100,000 组，定向 314 组 | 通过 |
| 独立 RTL | 两条稀疏指令各 65,536 种掩码 | 每条合法 1,296 种 |
| 独立 NEMU | 稀疏指令执行 131,072 次 | 合法 2,592 次，异常 128,480 次 |
| 整核差分 | 128 组寄存器用例 | 190 条点积指令，程序提交 2,926 条 |
| 整核差分 | 四条指令的 vm=0 编码 | 均触发非法指令异常 |

寄存器测试覆盖 v0 至 v31、源目的重叠和连续 32 次依赖累加。另用不同源数据交替执行分支、标准向量加法和四条点积指令，整核差分通过。该测试未统计实际预测错误次数。对本地指令表的 847 条 32 位字面编码做交集检查，未发现与四条实验编码冲突的其他条目。

原版扩展测试暴露了两个精确异常问题。第一，Dense VDOT 在 SEW 为 16 位且 VL 为零时漏报异常。原实现用无需写回条件屏蔽了配置检查。第二，DenseACC 在 SEW 为 16 位时触发异常，硬件的 mtval 为零，参考模型给出指令字。译码阶段的异常记录通路没有捕获执行阶段才发现的错误。

[精确异常修复](../experiments/finals/round5/patches/precision.patch)将配置检查移出写回条件，并从重排序缓冲区取得故障指令字。保留[原始失败记录](../experiments/finals/README.md)及完整 CSR 比较。修复八乘的[七项整核回归](../experiments/finals/round2/logs/check.log)全部以 `HIT GOOD TRAP` 结束，共提交 26,050 条指令，含运行库及校验。四个异常程序共触发 24 次预期异常，逐次检查 mcause=2、mepc、完整 mtval、vstart、vl、vtype、vcsr，末尾核对整个目的寄存器。

### 2.8.1 双八与五指令兼容性

| 层级 | 直接证据 |
|---|---|
| 整核 Difftest | 双八通过[非法配置](../experiments/finals/round5/evidence/screen.scMMJ605-trap.log)、[寄存器重叠](../experiments/finals/round5/evidence/screen.scMMJ605-regs.log)与[依赖链](../experiments/finals/round5/evidence/screen.scMMJ605-issue.log)检查 |
| 应用级整核 Difftest | 真实 W1、W2 和完整模型检验双行结果，16 步反馈逐位置核对 logits 和新增 KV |
| 独立 NEMU | [混合程序](../experiments/finals/round5/evidence/transition-nemu.log)覆盖五指令分支切换、两套尾部与掩码策略、零 VL、vstart 和回绕。102 为一个程序动态执行的扩展指令数 |

[覆盖矩阵](../experiments/finals/round5/COVERAGE.md)按指令区分整核与独立参考证据。四模式随机测试和稀疏元数据穷举的统计范围保持不变。

### 2.8.2 可配置点积与指令边界

[独立算术模块](../experiments/finals/round6/README.md)将构建参数 KIND 和逐请求 mode 分开。双八模式广播低八激活，单十六模式让上半乘法器读取独立的高八激活。十六项和最大为 262,144，直接用 19 位相加会溢出。实现将两组 19 位和分别符号扩展至 32 位，借用低字加法器合并，无旧 vd 依赖。

[单十六指令候选](../experiments/finals/round7/README.md)采用独立编码 `VDOT16.VV`（匹配值 `0xd2000057`，掩码 `0xfe00707f`），要求 e8、m1、VL=16、vstart=0、vm=1，结果占低 32 位，高 96 位清零。本地 849 条 Rocket BitPat 和 NEMU 译码表定向检查只命中新条目。四份增量补丁回放后八个文件相符。

Host 抽取的 C 分支和独立 SV 控制模型共用 40 例（32 合法、8 非法，种子 7），另检查 vm=0 与六模式切换。[轻量验证记录](../experiments/finals/round7/logs/light2.4pHCJ6wA/log)覆盖源码与模型，来宾程序只编译到目标文件。整核部署保留五条指令。多精度及参数化方案的算术吞吐与资源比较见[第三阶段](STAGE3_REPORT.md#36-可扩展性与实现边界)。

![可配置点积独立算术模块的单八、单十六和双八融合累加路径（稠密模式）](../results/final/figures/configurable_dot.png)
