# 山海核扩展验证与优化实验

本目录以主仓 c9ea86b0604b302fc23fd098736c9d8732d1e6cb 为起点。保留现有 main 与四条指令。候选补丁尚未写入 xs-env。当前首要风险是执行级异常的精确状态，见下方失败记录。

![固定输入上下文与独立算术模块的面积时序](screening.png)

左图是已有 148 个位置的 RTL 记录，虚线标出正式累计 128 位置。右图仅为独立组合数据通路，越靠左下面积和延迟越小。两图数据分别来自 [positions.csv](../../results/stage4/stories260k-context-512/positions.csv) 和 [独立综合](logs/dse.log)。

## 复现环境

在本目录运行，依赖原工作区 xs-env、models、csa-analysis、vdot_ppa_study 和 Mill 的既有 classpath。下列日志路径记录本次运行，复跑用新目录，不覆盖已有日志。脚本使用 Linux、GCC 15.2、独立 NEMU 裸机驱动 GCC 16.1、Verilator 5.051、NumPy 2.3.5、OpenJDK 21.0.12、Yosys 0.67+102、OpenSTA 2.7.0。输入指纹见 [environment.txt](logs/environment.txt)。原始失败与重试分别保留。

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run=$(mktemp -d "$PWD/../../../verify.XXXXXX")
python3 audit.py
bash rtl.sh
```

基线 rtl.sh 最后一项故意暴露现存错误，会返回非零。前序的 231386 是 10 万算术随机、314 定向和 131072 条掩码检查之和。随机序列固定为 20261219。提取范围不含普通 RVV 路径和提交。未测试非法掩码的数据位。角落检查在汇总行之后执行，以进程退出码判断。

## 异常与回归

| 整核原版测试 | 结果与解释 |
|---|---|
| [regs](logs/regs128.log) | 128 组用例，190 条自定义指令，程序总提交 2926。相同输入用于重叠检查 |
| [branch](logs/branch.log) | 127 轮分支、不同输入、VADD、背靠背模式切换和 RAW/WAW。未测误预测次数 |
| [vm](logs/trap-vm.log) | 4 个屏蔽编码负例通过 |
| [corner](logs/trap-corner.log) | e16 且 VL=0 的普通 Dense 漏报 EX_II |
| [regular](logs/trap-regular.log) | 首项 DenseACC e16 的 mtval 差异，后续配置不能计通过 |
| [metadata](logs/metadata.log) | 无效掩码的稀疏指令 mtval 应为 0xea2081d7，原核为 0 |

Dense 的无更新条件只适用于合法元素配置。其他三条要求 e8/m1、VL=8、vstart=0，稀疏另需四个合法半字节。候选 [candidate.patch](candidate.patch) 将配置错误与写回屏蔽分开，晚到的 EX_II 从 ROB 对应指令取 trapInst。ROB 现有指令字段来自 debug_microOp，使用该字段可能使综合保留更多寄存器，需评估。另有 [isolate.patch](isolate.patch) 已包含同一修复，二选一。两者相对当前本地香山源树，不能叠加。CSR 改动通过 Scala 编译，尚未通过新整核差分。严格探针现要求 mtval 等于指令字，早期测试的外部 Difftest 也始终比较该 CSR。

```bash
bash core.sh regs.py 4
bash core.sh regs.py 128
bash core.sh branch.py
for t in vm corner regular metadata; do
  python3 nemu.py trap "$t" || exit 1
  bash core.sh trap.py "$t" >"$run/$t.log" 2>&1 || echo "FAIL $t"
done
python3 nemu.py masks 64
python3 nemu.py masks 65536
```

core.sh 在独立工作区复制 AM 库并编译，原版 emu 与 NEMU 共同运行，seed 0、上限 90000 周期和 200 秒，仅用于短测。独立 NEMU 裸机测试逐指令执行，检查主程序完成标志。[穷举日志](logs/masks65536.log) 覆盖两条稀疏指令，合法 2592 次和异常 128480 次，检查结果或旧 vd 及 mcause、mepc、mtval、vstart、vl。不能据此认定整核异常通过。

## 算术 DSE 和模块综合

```bash
python3 -B dse.py
python3 prove.py .
for variant in fix original isolate; do
  opt=()
  if [ "$variant" != fix ]; then opt=("$variant"); fi
  python3 fix.py "${opt[@]}" >"$run/$variant.log" 2>&1 || exit 1
done
for variant in fix isolate; do
  bash unit.sh "$(head -1 "$run/$variant.log")/build/vdot-csa/VIAluFix.v" || exit 1
done
RTL_LOG_DIR="$run" bash ppa.sh
```

独立算术筛选以 0x7c19a2bf 初始化，4096 个输入各测四模式。[重复结果](logs/repeat-dse.log) 与首次一致。merged 在四模式共享低路最终加法，isolate 再门控高路输入。独立最坏路径分别改善 7.45% 和 17.82%，但 isolate 的普通 Dense 和 SparseACC 分别变慢 13.00% 和 2.51%。[SAT](logs/sat.log) 仅证明两个候选在任意两路 18 位有符号组和、四模式和 64 位旧值下的末级模加。两个 Chisel 候选以重新生成的完整 VIAluFix 独立检查数据与异常输出，见 [修复版](logs/unit.log) 和 [隔离版](logs/unit-iso.log)。

| VIAluFix 包装器 | 单元 | DFF | 面积 μm² | 建立裕量 ns |
|---|---:|---:|---:|---:|
| 原始 16ae9ddcd | 38120 | 1275 | 47406.520 | 6.2399 |
| Dense CSA | 42113 | 1295 | 52164.728 | 6.5122 |
| Dense + Sparse，FastSel 前 | 42716 | 1335 | 52821.482 | 6.2700 |
| FastSel | 42752 | 1335 | 52685.822 | 6.2282 |
| Current ACC | 43198 | 1375 | 53342.044 | 6.3264 |
| 仅执行级修复 | 43209 | 1375 | 53507.230 | 6.2418 |
| 执行级修复与隔离 | 43037 | 1343 | 53250.008 | 6.3499 |

Nangate45 typical、10 ns、统一 ABC 驱动与负载，单元类型见 [summary.txt](logs/summary.txt)，各版本原始映射和 STA 日志在 logs 子目录。原始包装器采用原源码和现有依赖。Dense 平衡树两次 ABC 映射超出试验时间，改用 csa-analysis 中 Dense CSA。原版、FastSel、Current 来自 ppa.log 的成功阶段，isolate 来自 more.log，fixed 与 sparse 来自 more2.log，Dense CSA 来自 csa-ppa.log。两次中断和日志名错误均保留。当前复跑入口统一为 ppa.sh。

隔离版对比仅修复版，面积减少约 0.48%，少 32 个触发器，全局裕量增加 0.1081 ns。VDOT 结果端点裕量 7.1344→7.0533 ns，端点数量不同。未测新候选功耗、布线寄生、整核成本或真实频率。保留 Current ACC 作为性能基线。

## 软件微基准

```bash
bash core.sh issue.py
bash core.sh tile.py 1
bash core.sh tile.py 4
bash core.sh attention.py 8
bash core.sh attention.py 128
python3 plot.py "$run/screening.png"
```

- [依赖链](logs/issue2.log) 每组 128 条 ACC，独立链数 1/2/4/8 时 Dense 中位 831/447/253/187 周期，Sparse 832/447/253/186。窗口含存储与 fence，不能当作纯发射间隔。
- [W1 前 32 行](logs/tile4.log) 输入 64，三轮中位 RVV Dot 1739，RVV Out 1908，展开四次 1874，DenseACC 875，预载 807。预载相对原内核减少 7.77%，尚未推广到整矩阵。
- [长度 8](logs/value8.log) 和 [长度 128](logs/value128.log) 的单头 Value 使用确定性构造输入，三轮轮换。原始、仅复用除法、按通道向量化中位数为 281/306/113 和 3757/2574/884。minstret 差值有波动，暂不作准确提交数。未把微基准结果计入模型加速比。

## 质量与自主生成

```bash
python3 mixed.py pilot
python3 mixed.py
python3 layer.py
python3 holdout.py
bash host.sh 2 >"$run/host2.log"
bash host.sh 128 >"$run/host128.log"
bash profile.sh "$run/host128.log" >"$run/profile.log" 2>&1
BUILD_ONLY=1 bash core.sh model.py 16 2
python3 nemu.py "$run/host2.log" 16
for n in 0 16; do python3 nemu.py "$run/host128.log" "$n"; done
```

沿用 12 条校准提示，按 Hessian 补偿后的 SwiGLU 误差和 W2 列范数选择 W1/W3 共同稀疏行，离线同步置换 W2 列。用 6 条提示筛选，门槛为相对同组 Dense 的 Top-1 下降至多 1 个百分点、余弦下降至多 0.001、轨迹 NLL 上升至多 0.02。全层方案未通过。首层 64 行在 552 个位置下降 1.09 个百分点，被拒绝。第二轮锁定首层 16 行，在 20 个新提示、1430 个参考位置上得到 98.60%→97.97%，余弦 0.999948→0.999880，NLL 0.62527→0.62873。[独立提示日志](logs/holdout.log) 不提供独立语料 PPL。单份填充线性层权重含缩放系数减少 768 字节，验证镜像保留双布局。完整模型采用每 8 行按 K 分片的紧凑顺序，筛选时按行对序列化，字节数相同，哈希不可混用。

[Host 输出与文本](logs/host128.log) 包含固定与反馈两种输入、原始与新 Value、两种权重布局。每种模型独立地从 BOS 开始执行 128 次 Argmax 反馈。[Dense NEMU](logs/nemu128-0.log) 和 [混合 NEMU](logs/nemu128-16.log) 在真实 RISC-V 指令上执行，两种路径逐元素比较，RVV 输出与各自 Host 文件逐字节一致。未进行自主反馈的整核 RTL 验证。Host 分段耗时见 [profile2.log](logs/profile2.log)，单位 ns，首版 Argmax 被编译器消除，复测已强制消费结果。Host 标量 Value 在第 65 至 128 个位置平均每位置的三轮中位计时反而从 18414 增至 20523 ns，不能把 Host 标量结果外推到向量硬件。

## 录屏和截图清单

以下命令在本目录展示已有原始日志，截图统一保存到工作区 finals-media/。待录制时再创建目录。异常修复前保留失败行。

| 文件 | 命令 | 内容和用途 |
|---|---|---|
| verification.png | `grep -hE 'PASS|GOOD TRAP' logs/{unit-iso,masks65536,regs128,branch}.log` | 按验证层次展示覆盖范围，报告 2.8 |
| attention.png | `grep -hE 'VALUE|GOOD TRAP' logs/value{8,128}.log` | 三轮原始周期与通过标记，报告 3.12.1 |
| generation.png | `grep 'NEMU PASS' logs/nemu128-*.log && tail -2 logs/host128.log` | 反馈文本及各自哈希，报告 3.12.2 |
| ppa.png | `awk '/^PPA/{print $1,$2,$3,$4,$5,$6}' logs/summary.txt` | 单元数、触发器、面积和裕量，报告 3.12.3 |
| demo.mp4 | `python3 audit.py && python3 nemu.py masks 65536` | 展示本地重跑，随后展示候选补丁、差分失败、模型日志与 PPA 取舍 |

[第二轮整核修复、真实模型反馈、吞吐 DSE 与物理实验](round2/README.md) 包含独立复现入口、原始日志、失败记录和口径说明。历史基准继续保留。
