# 山海核双八元素融合累加实验

从主仓 `experiments/finals` 运行。基准 main c9ea86b0604b302fc23fd098736c9d8732d1e6cb 带本地已验证修改。所有工作树和二进制单独保留。首行绝对路径指向本机临时目录。复现请复制实验目录或在独立工作区用同名新日志，避免覆盖现有实验。脚本读取 round2/inputs.py 定位 Host、激活和 KV 快照。单人项目，正式 PDF 和提交包保持原样。

## 指令与硬件

实验指令 VDOT2ACC.VV 使用 OPIVV，掩码 0xfe00707f，匹配值 0xce000057，vm=1，SEW=8，LMUL=1，VL=8，vstart=0。扩展使用本地保留空间，未取得标准编码分配。扫描本地 rocket-chip 的 848 条 32 位 BitPat 仅命中自身。相同 funct6、不同 funct3 的普通 RVV 保持原译码。旧四条语义不变。非法配置触发非法指令异常，保留目的寄存器和向量配置，mtval 返回故障字。

读取 vs1 低 8 个有符号字节，vs2 全部 16 个有符号字节和旧 vd 的低两个 32 位字。每个结果独立按 2³² 回绕，并将 vd 高 64 位清零。两个通道允许与源寄存器别名。

```text
vd[r] = (old_vd[r] + sum(vs1[j] * vs2[8*r+j], j=0..7)) mod 2^32, r=0,1
```

低路沿用八乘共享网络。新八乘仅在双八模式放行高半权重，复用稀疏高路末级累加器。保持原有 128 位写回、旧 vd 依赖、异常路径和 CertainLatency(1)。VFEX0、VFEX2 分别接 VfRD 0–2、3–5 与 VfWB 0、1，与相邻单元共享端口。未改唤醒或旁路。没有新增物理 RF 端口。计算所需的读写操作数见 [流量表](logs/traffic.csv)，没有逐拍端口冲突率测量。

源补丁顺序为上级 candidate.patch、patches/xs.patch，再分别在 rocket-chip、yunsuan 和 NEMU 子仓应用各自 patch。起点是含四指令的本地工作树。overlay.py 和 reference.py 自动创建副本，已经手动应用时勿重复应用。

## 复现步骤

```bash
export PYTHONDONTWRITEBYTECODE=1
python3 round3/reference.py >round3/logs/ref2.log 2>&1
python3 round3/overlay.py >round3/logs/overlay.log 2>&1
for i in {0..7};do python3 round3/nemu.py round3/kernel.py "$i";done
for i in 1 4 6 0 2 3 5 7;do python3 round3/nemu.py round3/supply.py "$i";done >round3/logs/supply.log 2>&1
python3 round3/traffic.py
bash round3/validate.sh
bash round3/ppa.sh >round3/logs/ppa.log 2>&1
python3 round3/energy.py 8
python3 round3/energy.py 128
python3 round3/units.py
python3 round3/compare.py
bash round3/resume.sh
```

复用轮二缓存。pre 独立 CSR 和 DecodeUnit 除顶层 reset 类型外与原顶层匹配。旧 classpath 的独立算术单元另含 CSA 改动，未采用该部分。以当前 Chisel 源文件重编的 post 整体替换 6 个 DecodeUnit、2 个 VIAluFix 和 1 个 CSR，检查原 SimTop.fir 固定哈希及各副本端口、实例绑定。完整 firtool 降级、Verilator、make -j2，保留 Difftest 和 CSR 比较。旧指令回归使用原 NEMU，新功能和模型实验用只新增 pair 语义的隔离 NEMU。没有重新展开无关的全顶层 Scala。

```bash
BUILD_ONLY=1 bash core.sh round3/fair.py old 2 >round3/logs/fair-build.log 2>&1
python3 round3/images.py round3/logs/fair-build.log >round3/logs/images.log
for m in old sw rv16 p16 g16 u16 pack16 pipe16 g8;do python3 round3/replay.py "$m";done >round3/logs/pc.log
python3 round2/limited.py bash round3/measure.sh ../../../xs-env/XiangShan/build/emu old >round3/logs/legacy.log 2>&1
bash round3/baselines.sh
bash round3/accept.sh
```

每个全模型镜像由单一 ELF 派生，仅选择字和 36 个 d 数组内的权重排列不同。没有运行时重排，物理权重 263168 B 含补齐，不含缩放、嵌入及其他参数。每次单独启动，以种子 0 和相同初始条件执行两步。BOS 1，预测 403 反馈为下一步输入，再预测 407。计时从 forward 前至 argmax 后，每步在计时外比对 512 项 Host logits，最后集中输出。第二位置继承首位置的实际缓存和 KV，地址布局相同，访问轨迹由内核决定。不能从一次两步冷启动推断稳态长文本速度。

RVV 采用 16 行输出并行、K 展开 4、vsext 和 vwmacc.vx。old 直接保留历史 DenseACC 汇编，sw 以 16 B 权重配合 vslidedown，均在同一公共程序中重测。使用轮二 RMSNorm、RoPE、分块 QK、Softmax、Value、SwiGLU、残差、Argmax 和 RVV 反量化。双八将 16 行每 K8 条带打包为 128 B，两个相邻行共享一个 16 B 寄存器。v1/v2 为两组激活，v8–v15 为八条独立累加链，v16–v23 和 v24–v31 是两组权重。vl8re8 仍涉及八个寄存器和 128 B 流量。首条带先算再装第二条带为 u16，两组都先装再计算为 pipe16。后者是双缓冲预加载，未实现跨循环硬件预取。

minstret 窗口使用外层两个 CSR 读取，短窗口有波动。replay.py 在独立 NEMU 使用单独的 flash 入口调用原 RAM 镜像中的 main，避开独立平台缺失的 UARTLite，按两个 mcycle PC 计数。该辅助计数不提供 RTL 周期。标准整核实验保留原 AM 启动过程。logs/validate.log 为另一 GCC16 裸机驱动，指令数不可混用。

## 矩阵与流水线筛选

[五种形状的完整计时](logs/screen.scMMJ605/pick.log) 每行次序为形状、实现、正序周期与 minstret、反序周期与 minstret。每轮逐个核对所有 INT32。先固定两轮均值 × 形状次数，K/V 10、Q/O 10、W1/W3 10、W2 5、分类头 1。五种形状代表整个模型的矩阵尺寸，取样权重仅来自第一层和分类头。八个实际矩阵在 NEMU 均已单独验证。筛选值受冷热顺序影响，不等于模型窗口周期。

| 方式 | 加权筛选分数，越小越好 |
|---|---:|
| RVV 16 行 | 262516.5 |
| 历史八乘 | 119084.5 |
| 旧指令滑移拆对 | 92756 |
| 旧指令分组加载再滑移 | 78216 |
| 原 SparseACC 互补双四 | 99215 |
| 双八独立加载 | 62880.5 |
| 双八分组加载 | 39637.5 |
| 双八展开两组 | 37403 |
| 双八滑移打包输出 | 38696.5 |
| 双八双缓冲 | 36443.5 |

双四以 0x3333、0xcccc 两条合法 SparseACC 严格还原同一稠密结果，对齐存储使读量翻倍。它是现有硬件的双四供数实验，无法推断轮二独立原生双四算术模块的整核时延。pipe16 在正反顺序交界连续运行，必须用冷启动全模型复核。W1 的组加载指令从 p16 的 704 降到 88，权重仍为 11264 B。相对 old 的 1408 次点积、4224 个点积源、1408 个点积目的，pipe16 分别减半。存储结果从 176 次减至 88 次，写入量仍为 704 B。pack16 降至 44 次但引入 44 次滑移。

[独立链计时](logs/screen.scMMJ605/issue.log) 每次 128 条，三次中位。1/2/4/8 链的旧指令为 831/447/253/187 周期，双八为 832/447/253/186 周期。8 链双八有效值 1.453 周期/条，单链为 6.50。包含结果存储和 fence，不是硬件逐拍发射跟踪。

## 模块级 PPA

Nangate45 typical，10 ns，输出负载 5 fF，Yosys/ABC、OpenSTA。计入整个 VIAluFix，不含另一份实例、译码、ROB、存储和整核其他逻辑。采用映射后零延迟 VCD 活动，8 组 pilot 后跑 128 个任务，致密 seed 20261222。覆盖率和检查见 [原日志](logs/power128.log)。

| 实现 | 单元 | DFF | 面积 µm² | 全局 setup slack ns | 点积端点 slack ns | 双行致密 pJ | 稀疏 pJ |
|---|---:|---:|---:|---:|---:|---:|---:|
| 修复版 | 43209 | 1375 | 53507.230 | 6.2418 | 7.1344 | 100.9754 | 57.6212 |
| 双八硬件跑旧指令 | 47283 | 1407 | 58136.428 | 6.3964 | 7.1049 | 104.0457 | 59.3751 |
| 双八硬件跑双八 | 47283 | 1407 | 58136.428 | 6.3964 | 7.1049 | 79.0515 | 59.3751 |

同一对输出从两拍变一拍。平均动态功耗由 3.8081 增至 6.5705 mW，漏电由 1.2407 增至 1.3347 mW，单位任务总能耗下降 21.71%。兼容旧指令和稀疏任务能耗均上升约 3%。全局裕量改善同时点积端点裕量收窄，不能推断整核频率。门级估计不代表芯片实测或完整推理能耗。

## 完整 Transformer 结论

**本轮性能候选为 VDOT2ACC.VV + u16。** 相同调用约定、精度、公共内核和初始化下，对照 RVV 的 553235 周期，u16 两步 222257 周期，达到 **2.489168×**。相对历史内核同条件重测减少 103241 周期（31.72%），相对最快原硬件 swg 减少 66639 周期（23.07%）。若跨调用约定用本轮最快 RVV 552817 周期作保守参照，为 **2.487287×**。没有达到 2.5×。以配对对照为准还需减少 963 周期。只有两次连续前向，未外推长序列加速。

![两步整核和单头快照](performance.png)

| 整核与内核 | 位置 0 | 位置 1 | 两步周期 | 两步 minstret | 同镜像 NEMU 指令 | RVV 倍数 |
|---|---:|---:|---:|---:|---:|---:|
| 原版历史汇编 | 168241 | 157257 | 325498 | 324405 | 324428 | 1.6997 |
| 修复版历史汇编 | 168241 | 157257 | 325498 | 324405 | 324428 | 1.6997 |
| 修复版 sw | 161985 | 154594 | 316579 | 292461 | 292420 | 1.7475 |
| 修复版 swg | 148297 | 140599 | 288896 | 242229 | 242188 | 1.9150 |
| 修复版 RVV | 295721 | 257514 | 553235 | 251381 | 251340 | 1 |
| 双八版 RVV | 295721 | 257514 | 553235 | 251381 | 251340 | 1 |
| 双八版 pipe16 | 117429 | 106272 | 223701 | 125029 | 124968 | 2.4731 |
| 双八版 u16 | 116743 | 105514 | 222257 | 125009 | 124968 | 2.4892 |
| 双八版 split16 | 117903 | 104983 | 222886 | 129681 | 129640 | 2.4821 |
| 双八版叶函数 RVV | 295138 | 257679 | 552817 | 246512 | 246456 | 1 |
| 双八版叶函数 u16 | 118439 | 105461 | 223900 | 120125 | 120084 | 2.4690 |

[完整 CSV](logs/full.csv) 保存分位置周期、minstret 和配对值。[原始整核日志](logs/raw) 保留每个程序的提交总数和总周期。历史版本使用当前公共算子和原样历史汇编，RVV 分母取修复版同条件结果。修复版和双八版的 RVV 逐位置相同。修复版缺本地 constantin.txt 时使用编译默认值，轮二已核对 45 项。原版和双八版 constantin.txt 哈希相同。原始 1.937× 的执行顺序不同，不据此计算本轮收益。未以额外冷启动冲淡某一候选的时间。

用同一 10 ns 时钟做模块面积归一化，以 8 链有效点积吞吐和单实例映射面积计算，(187/186) × 2 × (53507.230/58136.428) = 1.851 倍。将 swg 与 u16 的两步吞吐按同一模块面积归一化，代理指标为 1.196 倍。两者都不包含整核面积，不能当作整核单位面积性能。双八在稠密负载上有实质收益，原共享八乘加 swg 仍是低面积、兼容稀疏的备选。未替换已有验证版。

## 迭代与负结果

- W1 的小样本双缓冲领先。全模型 u16 反而少 1444 周期，两者 PC 步数相等，因此按全模型选型。互补双四的权重流量和分组解包降低了优势。
- [写回消融](logs/refine.jDe7KYrU/scores) 以 W1 和 W2 正反均值以及 2×W1+W2 选型。m8 清零、保持 e8 存储并把一个 vl8re8 拆成两个 vl4re8 的 split16 在微筛中获胜，但完整模型比 u16 多用 629 周期。一次 vsseg8e64 降低指令数却代价较高。筛选时最先执行的内核有冷启动开销，不能直接比较成端到端收益。
- [叶函数对照](logs/leaf.qzXUeokJ) 同时移除 RVV 和 u16 每个块的 11 条栈帧和参数搬运指令。两端每步 222 个块，两步各少 4884 条 PC 步数。相对原先，RVV 少 418 周期，u16 多 1643 周期，未采用。程序集两个函数槽外的 1108732 B 镜像内容已逐字节核对。
- [ALU 兼容回归](logs/raw/compat) 用原 NEMU 跑 7 个程序，合计提交 26050 条。另有 [8 个新异常](logs/raw/screen.scMMJ605-trap.log)、[128 组寄存器与别名](logs/raw/screen.scMMJ605-regs.log) 和依赖链，随后才进入矩阵和全模型。总计 32 个 Difftest 程序，不能称为 32 条指令或随机用例。独立 NEMU 及门级检查另计。新双八未做完整形式化证明。
- [快照 8](logs/raw/controls.BVvbnQXA-head8.log) 和 [快照 128](logs/raw/controls.BVvbnQXA-head128.log) 先清除最后一行，写回真实的 K 和 V，再验证全部写回数据及单头输出。各执行三次。按各列中位数，KV 追加 107/108、QK 123/1060、指数与求和 172/2215、Value 220/958 周期。KV 追加每层一次，其他三项为单头，Value 内含除法和 V 读取。整模型第二位置每种路径均进入 40 次 qk8、soft 和 value8，首位置走单元素捷径。
- [单头 Softmax](logs/raw/screen.scMMJ605-soft128.log) 按三次轮换中位数，128 位置将 m2 分两组展开并依次归约，2227 降至 1696 周期（23.84%），m4 为 1714。[8 位置](logs/raw/screen.scMMJ605-soft8.log) 三者分别为 172、178、235 周期。核对指数项、分母与 Value 参考。只作为长上下文候选，未混入原统一计时镜像。不把快照等同于 128 步整核实测。
- 限制包含单一确定性序列，单次配对窗口，无跨输入置信区间。时序与功耗仅限完整 VIAluFix 的布局前估计。没有本轮整核功耗、详细布线或物理签核。

## 额外实验与内核复用

```bash
export PYTHONDONTWRITEBYTECODE=1
BUILD_ONLY=1 bash core.sh round3/swg.py >round3/logs/swg-build.log 2>&1
python3 round3/swg.py round3/logs/swg-build.log >round3/logs/swg-image.log
python3 round3/replay.py swg >round3/logs/swg-pc.log
bash round3/extra.sh
bash round3/refine.sh
BUILD_ONLY=1 bash core.sh round3/leaf.py 12 >round3/logs/leaf-build.log 2>&1
python3 round3/leaf_check.py round3/logs/leaf-build.log
python3 round3/images.py round3/logs/leaf-build.log >round3/logs/leaf-images.log
for k in u16 rv16;do IMAGES=round3/logs/leaf-images.log python3 round3/replay.py "$k";done >round3/logs/leaf-pc.log
bash round3/leaf.sh
python3 round3/export.py --check
python3 round3/nemu.py round3/check_export.py 4
python3 round3/verify.py
python3 round3/plot.py
```

[选定头文件](shanhai_dot2acc16.h) 从 kernel.py 的 u16 生成，供 VLEN=128 的标量 ABI 调用。生成命令为 `python3 -B round3/export.py --header frame`。离线运行 `python3 -B round3/export.py --pack ROWS K input.int8 output.bin`，将行主序 INT8 矩阵补齐到 16×16 的整数倍并交错。激活也补零至 kp。每 16 行调用 `shanhai_dot2acc16(a, w + row*kp, z + row, kp/8)`，只消费有效行，保持外部反量化顺序。设置 VS，清零 vstart，使用与 core.sh 相同的标量 ABI 和禁用自动向量化的编译选项。头文件使用独立汇编，调用边界不要保留活跃向量寄存器。已核对全部八种打包数据及实际 172 维补齐。

swg 与 split16 只在独立镜像的原函数槽中更换无外部引用的汇编，用不可达填充固定后续地址。叶函数对照也只改变两个原槽位。所有整核试验正常启动 AM。额外日志目录由 mktemp 生成，重测后设置 CONTROLS、SCREEN、EXTRA、REFINE、LEAF 指向对应目录，再运行 `python3 -B round3/report.py`。旧日志与镜像不动。原始结果的本地哈希用 `sha256sum -c --quiet round3/archive.sha256` 核对。
