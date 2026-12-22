# XiangShan VDOT：INT8 向量点积与 Transformer 推理加速

## 项目简介

本项目基于香山昆明湖 V2，在向量整数执行单元 `VIAluFix` 中实现 INT8 稠密点积、2:4 结构化稀疏点积及融合累加指令，面向边缘端语言模型推理中的矩阵向量乘法（GEMV）。硬件采用共享乘法器、FastSel 激活选择逻辑与 CSA 归约网络，软件结合寄存器分块、稀疏权重布局、量化复用及 RVV 动态量化，实现真实预训练 Transformer 模型的完整前向计算。

**部署版本采用五条指令的双八执行单元和 `zero` 内核。** 在 Stories260K Dense INT8 上，从 BOS 开始连续生成两个 Token，完整 Transformer 前向及 Argmax 相对优化后的标准 RVV `rv2` 加速 **2.256×**。独立校验镜像在整核 Difftest 下连续自主生成 16 步。

[部署与复现](experiments/finals/round5/README.md) · [指令覆盖](experiments/finals/round5/COVERAGE.md) · [设计报告](docs/STAGE2_REPORT.md) · [性能报告](docs/STAGE3_REPORT.md)

## 性能概览

| 部署指标 | 结果 |
|---|---:|
| 两步完整前向及 Argmax，三轮冷启动中位数 | 375,182 → 166,330 周期，减少 55.67% |
| 单个 VIAluFix 映射面积，修复八乘 → 双八 | 53,507.230 → 58,136.428 µm²，增加 8.65% |
| 稠密双行更新，门级估算 | 100.975 → 79.052 pJ/任务，降低 21.71% |

以下为八乘设计的独立内核和融合累加对照，分别使用各自的基线。

| 指标 | 结果 |
|---|---:|
| 真实稠密 FFN GEMV | 2.87× |
| 真实稀疏 FFN GEMV（紧凑布局） | 3.59× |
| 真实稀疏 FFN GEMV（对齐布局） | 4.15× |
| 合成 GEMV 单形状峰值 | 5.64× |
| RVV 动态量化内核 | 最高 7.59× |
| VIAluFix 融合累加功能映射面积增量 | 1.246% |
| Dense / Sparse 链式累加任务估算能耗降幅 | 56.11% / 56.48% |

GEMV 加速以对应实验中较快的已测试标准 RVV 内核为基准。稀疏结果为相同剪枝权重上的内核比较，完整模型采用稠密 INT8。面积及能耗为布局布线前的执行单元级评估。

## 指令与微架构

| 指令 | funct6 | 运算 |
|---|---|---|
| Dense VDOT | `111001` | 八对有符号 INT8 元素点积，输出一路 INT32 结果 |
| Sparse VDOT | `111010` | 2:4 结构化稀疏点积，输出两路 INT32 结果 |
| Dense VDOTACC | `110010` | 稠密点积与旧目的寄存器低 32 位融合累加 |
| Sparse VDOTACC | `111011` | 两路稀疏点积与旧目的寄存器对应部分独立融合累加 |
| VDOT2ACC.VV | `110011` | 共享八个激活，完成两行各八项的稠密点积与融合累加 |

原四条指令共享低八路乘法器。双八将同一组激活同时送给两组乘法器，读取两行权重，各自加到旧 `vd` 的一个 32 位字，结果独立模 2³² 回绕。译码显式跟踪旧目的依赖。五条均使用 e8、m1、vm=1，除基础 Dense VDOT 外要求 VL=8、vstart=0。稀疏指令另检查元数据。

Rocket Chip、YunSuan、XiangShan 和 NEMU 的[部署补丁链](experiments/finals/round5/patches/)包含精确异常修复和双八扩展。

## 功能验证

| 验证项目 | 结果 |
|---|---|
| 独立 Dense / Sparse RTL | 6,010 组测试向量通过 |
| 指令 Difftest | Dense 76/76 通过，全零边界测试通过 |
| 融合累加 | DenseACC 64 组输入；已测试的连续依赖、回绕、寄存器重叠及向量策略组合通过 |
| 候选累加架构 | 16,384 组算术测试向量通过 |
| INT8 MLP | 32/32 预测与参考一致，31/32 分类正确 |
| 真实 FFN | 24 项内核检查通过 |
| RVV 动态量化 | 48 组输入与标量参考精确一致 |
| 完整 Transformer | 两位置参考检查及 NEMU Difftest 通过，三轮交替性能测试通过 |
| 长上下文连续前向 | 128/128 累计参考一致，实际 148 个位置通过（无 Difftest） |
| 门级网表 | Dense / Sparse 链式累加任务参考检查通过 |

测试范围及原始记录见 [功能验证](docs/STAGE2_REPORT.md)、[性能评估](docs/STAGE3_REPORT.md) 和 [实验记录](results/stage4/)。

[扩展回归](experiments/finals/README.md)覆盖 10 万组独立 RTL 随机算术测试、两条稀疏指令的全部元数据和整核寄存器测试。修复了非法 SEW 与零 VL 组合漏报及异常 `mtval` 差异。修复版通过七项整核兼容回归，双八另通过异常、寄存器别名和依赖链测试，保留完整 CSR 比较。

## GEMV 与 Transformer 推理

在 64→32→10 INT8 MLP 中，融合累加内核相对 PairAcc 减少 26.00% 的执行周期。GEMV 实现包含标准 RVV Dot、RVV Out 与自定义 DenseACC、Sparse10、Sparse16 内核。Sparse10 使用 10 字节紧凑记录，减少 37.5% 的权重记录空间（保护区另计）；Sparse16 使用 16 字节对齐记录，降低访存及指令开销，但不减少记录字节数。

完整模型采用 Stories260K（5 层 Transformer，模型维度 64，FFN 隐藏维度 172，词表大小 512）。线性层使用逐输出通道 INT8 权重量化、动态激活量化及 INT32 累加，非线性计算保留 FP32。共享输入量化复用将每位置量化调用从 36 次减少至 21 次，并使用标准 RVV 加速动态量化。

### 完整模型性能

`zero` 以 16 行为一块，K=64 时让激活常驻寄存器，K=172 补至 176 后分段处理。`rv2` 使用两条独立 `vwmacc` 链。两端共享量化、反量化顺序和注意力优化，同一 ELF 只改变内核选择与权重布局。整核开启 Difftest，种子 0，每次独立冷启动，按 `rv2 → zero` 交替三组。每步从完整前向计至 Argmax，校验和输出在窗口外。

| 内核 | 位置 0 周期 | 位置 1 周期 | 总周期 | minstret |
|---|---:|---:|---:|---:|
| rv2 | 200,254 | 174,928 | 375,182 | 158,795 |
| zero | 92,690 | 73,640 | 166,330 | 84,750 |

[三组计数](experiments/finals/round5/evidence/windows.csv)分别一致，输入 BOS 1，预测 403 后回送得到 407。低面积备选为修复八乘搭配 `swg`，单次实测 249,221 周期。

### 八乘固定输入对照

以下数据保留固定输入和不同公共软件下的结果，独立计算加速比。


| 轮次 | RVV Out 周期 | DenseACC 周期 | 加速比 |
|---|---:|---:|---:|
| 0 | 608,350 | 301,968 | 2.015× |
| 1 | 570,560 | 294,537 | 1.937× |
| 2 | 570,098 | 292,409 | 1.950× |
| **中位数** | **570,560** | **294,537** | **1.937×** |

两种模式采用统一软件优化条件，交替执行，每组处理两个固定 Token 位置。计时包含完整前向计算及 Argmax，不包含 Tokenizer、参考校验及日志输出。性能测试关闭 Difftest，另有独立完整模型差分验证：[性能日志](results/stage4/rvvquant-final/run.log) · [Difftest 日志](results/stage4/rvvquant-e2e/run.log)。

### 长上下文连续前向验证

在 512 Token 容量配置的 Stories260K 模型中，前 128 个连续位置的 Python Top-1、Host Top-1 与 Host Hash 均达到 128/128 一致。实际运行共通过 148 个连续位置，随后主动终止；未完成 512 位置测试。该实验关闭 Difftest，属于 RTL 应用级参考验证，不用于计算新的加速比。

[检查点与统计](results/stage4/stories260k-context-512/summary.md) · [完整原始日志](results/stage4/stories260k-context-512/run.log) · [测试源码](software/final/apps/vdot-stories260k-context-512/)

### 模型质量

比较幅值剪枝、激活感知剪枝及 Hessian 辅助权重补偿。在独立提示词的 277 个 FP32 参考轨迹位置上，Dense INT8 的 Top-1 一致率为 99.64%，补偿稀疏候选为 82.31%。稀疏候选未达到质量筛选目标，因此完整模型采用 Dense INT8，稀疏指令通过同权重 GEMV 实验独立评估。

### 自回归生成与混合稀疏

双八 `zero` 每步将实际 Argmax 送回模型。[16 步整核校验](experiments/finals/round5/evidence/rtl16.log)逐位置检查 512 项 logits 和新增 KV，独立 NEMU 对 Host 核对 logits 与全部有效 KV 前缀。[解码结果](experiments/finals/round5/evidence/decode.log)为 “Once upon a time, there was a little girl named Lily. She”。该镜像用于验证反馈正确性，性能取自独立的两步镜像。


[模型实验](experiments/finals/model.py)将首层 W1、W3 的 16 个隐通道配对稀疏化，同步重排 W2 的列。独立 NEMU 和 Host 分别从 BOS 开始执行 128 步贪心反馈，Dense 和混合模型各自的 RVV 与自定义路径输出一致。该验证不提供 RTL 生成速度。在另取的 1,430 个 FP32 参考位置上，Dense 和混合模型的 Top-1 一致率分别为 98.60% 和 97.97%。混合方案节省 768 字节线性层权重，默认部署仍采用 Dense。

## PPA 与架构探索

[同条件映射](experiments/finals/round5/data/mapped.csv)采用 Nangate45 typical、10 ns。修复八乘与双八的全模块最差 setup 裕量分别为 6.2418、6.3964 ns。按 100 MHz 零延迟 VCD [估算等任务能耗](experiments/finals/round5/data/power.csv)，双八把稠密双行更新从两拍缩至一拍，稀疏任务能耗则从 57.621 升至 59.375 pJ。[物理检查点](experiments/finals/round5/PHYSICAL.md)仅在相同阶段比较，以上均为布局前模块结果。

[独立 Dot 实验](experiments/finals/round6/README.md)复用双八阵列支持单路十六项 INT8 点积，映射面积比独立双八增加 4.402%。INT16 独立阵列与两拍共享方案、128/256/512 位串行与并行实现均通过独立 RTL 测试。[VDOT16.VV 源码候选](experiments/finals/round7/README.md)通过 Host 与独立 SV 模型检查，部署仍为五条指令。

### 八乘融合累加的成本与收益

使用 Yosys/ABC、Nangate45 typical 工艺库与 OpenSTA 比较 Current ACC、Fused CSA、Hybrid Shared、Hybrid Split 四种架构。Hybrid Shared 在独立算术模块中具有较低的时序需求，但集成到完整 VIAluFix 后面积和全局时序需求均有所增加，因此采用 Current ACC。

| 指标 | FastSel（无融合累加） | Current ACC |
|---|---:|---:|
| 标准单元数 | 42,752 | 43,198 |
| 映射面积（μm²） | 52,685.822 | 53,342.044 |
| 最差 Setup Slack（ns） | 6.2282 | 6.3264 |
| 10 − Slack（ns） | 3.7718 | 3.6736 |
| VDOT 相关 Slack（ns） | 7.8870 | 7.0977 |

统一映射条件下，原始 VIAluFix 包装器面积为 47,406.520 μm²，Current ACC 相对原始包装器增加 12.52%，相对 FastSel 增加 1.246%，全局时序需求下降 2.604%。STA 使用 10 ns 理想时钟约束；VDOT 相关端点集合随新增指令变化，不直接等同于原指令组合延迟变化。

| 模式 | VDOT + VADD（pJ/任务） | VDOTACC（pJ/任务） | 降幅 |
|---|---:|---:|---:|
| Dense | 122.04 | 53.57 | 56.11% |
| Sparse | 132.12 | 57.50 | 56.48% |

能耗根据 128 个相同链式任务、100 MHz 理想时钟、零延迟门级仿真及 VCD 活动标注估算，不包含整核调度、布线寄生及时钟树。

实验记录：[架构筛选](results/stage4/csa-hybrid/summary.txt) · [面积及时序](results/stage4/final-ppa-matched/summary.txt) · [能耗统计](results/stage4/final-ppa-matched/workload-energy-128/summary.txt)。

## 复现方法

### 双八部署

[冻结索引](experiments/finals/round5/FREEZE.md)对应工作区独立副本 `r5final.20261222/round5`。从工作区根目录只读查看结果表与覆盖范围。

```bash
cd r5final.20261222/round5
bash run.sh info
```

[复现说明](experiments/finals/round5/README.md)区分运行快照与公开源码恢复。双八使用增量生成的整核模拟器。公开补丁链已在独立导出树应用，干净软件构建的 9 份 RAM 镜像逐字节一致。`perf2` 对应计时，`kv16` 对应反馈校验。

### 八乘固定输入实验


需要 Linux、Git、启用 flakes 的 Nix 及足够的内存和磁盘空间。工作区结构如下：

```text
workspace/
├── xs-env/
└── cie2026-jade-vdot/
```

使用 [xs-env](https://github.com/OpenXiangShan/xs-env) 管理上游工程，在独立干净的工作区使用 [patches/final/](patches/final/) 记录的基础 Git 提交及对应子模块版本，不直接使用上游最新 HEAD。工具环境见 [环境配置](docs/STAGE1_ENVIRONMENT_AND_VADD.md)。

从 workspace 目录应用八乘四指令补丁（无需叠加 `patches/s24/`）：

```bash
bash cie2026-jade-vdot/scripts/apply-final-patches.sh "$PWD/xs-env"
```

将 [software/final/apps/](software/final/apps/) 中所需应用目录复制到 `xs-env/nexus-am/apps/`，避免覆盖已有的不同版本。随后构建处理器及 NEMU：

```bash
cd xs-env
nix develop -c bash -c 'source ./env.sh && bash ../cie2026-jade-vdot/scripts/build.sh "$PWD"'
```

在 Nix 开发环境中，从 workspace 目录执行完整模型性能测试：

```bash
APP="$PWD/xs-env/nexus-am/apps/vdot-stories260k-rvvquant-final-2-r3"
make -C "$APP" ARCH=riscv64-xs -j2
"$PWD/xs-env/XiangShan/build/emu" --no-diff -C 150000000 \
  -i "$APP/build/vdot-stories260k-rvvquant-final-2-r3-riscv64-xs.bin"
```

预期结束标志为 `STORIES RVVQUANT FINAL ALL PASS` 和 `HIT GOOD TRAP`。其他应用及差分验证说明见 [应用复现指南](software/final/README.md)。PPA 实验需准备 Yosys/ABC、OpenSTA、Nangate45 工艺库等工具；大型映射网表和 VCD 需重新生成。

## 目录结构

| 路径 | 内容 |
|---|---|
| [patches/final/](patches/final/) | 八乘四指令硬件及 NEMU 补丁、基础版本和校验和 |
| [software/final/](software/final/) | 应用源码、模型数据及复现说明 |
| [scripts/final/](scripts/final/) | 应用生成、模型质量评估与 PPA 脚本 |
| [results/stage4/](results/stage4/) | 主要实验日志、统计、配置及验证源码 |
| [results/stage2/](results/stage2/) · [results/stage3/](results/stage3/) | 功能验证与性能评估截图 |
| [docs/](docs/) | 技术报告 |
| [experiments/](experiments/) · [patches/s24/](patches/s24/) · [results/vdot-s24/](results/vdot-s24/) | 基础点积、归约结构及对照实验 |

## 技术文档与演示

| 内容 | Markdown | PDF | 视频 |
|---|---|---|---|
| 环境配置与 VADD 验证 | [MD](docs/STAGE1_REPORT.md) | [PDF](submission/pdf/STAGE1_REPORT.pdf) | [视频](submission/videos/STAGE1_VIDEO.mp4) |
| VDOT 指令设计与功能验证 | [MD](docs/STAGE2_REPORT.md) | [PDF](submission/pdf/STAGE2_REPORT.pdf) | [视频](submission/videos/STAGE2_VIDEO.mp4) |
| 协同仿真、性能与 PPA 评估 | [MD](docs/STAGE3_REPORT.md) | [PDF](submission/pdf/STAGE3_REPORT.pdf) | [视频](submission/videos/STAGE3_VIDEO.mp4) |

## 参考项目

[XiangShan](https://github.com/OpenXiangShan/XiangShan) · [xs-env](https://github.com/OpenXiangShan/xs-env) · [NEMU](https://github.com/OpenXiangShan/NEMU) · [llama2.c](https://github.com/karpathy/llama2.c) · [Stories260K](https://huggingface.co/karpathy/tinyllamas/tree/main/stories260K)

第三方组件来源及许可见 [THIRD_PARTY.md](software/final/THIRD_PARTY.md)。
