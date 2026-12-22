# 山海核第二轮实验复现

运行位置为主仓的 `experiments/finals`。基准提交 `c9ea86b0604b302fc23fd098736c9d8732d1e6cb`，包含本地已验证但尚未提交的上轮修改。保留工作区 `finals-snapshot` 及原版仿真器。命令中所有路径相对该运行位置，耗时任务逐个运行。新结果用新的输出目录，勿覆盖归档日志。所有整核试验固定 seed 0 并开启原 NEMU Difftest。

## 精确异常

`candidate.patch` 位于上级目录。VDOT 配置非法即使 VL=0 也须触发异常。执行级才确定的非法元数据及配置使译码记录无法提供正确 mtval。修复限定为 ROB 故障项、非中断、非法指令异常及四个自定义编码，直接传递完整指令字。普通指令继续使用原有路径。

`bash round2/rebuild.sh` 需本地 Mill 缓存、已验证 SimTop.fir、原 time.log 和 Nix 环境。新脚本组合了实测分步命令，跳过 5500 MiB 堆上未完成的整顶层展开。只展开两个 Chisel 模块，检查原始哈希和语句位置后更新两处 VIAluFix 和一处 CSR 的 FIRRTL，完整运行单线程 firtool 1.62.1 和 Verilator 5.048，关闭波形，make -j2，最后跑回归。该流程依赖现有父 FIRRTL。已构建时直接使用下列命令。

```bash
d=$(head -1 round2/logs/elab2.log)
bash round2/regression.sh "$d/build/emu"
```

[回归总表](logs/check.log) 中七个程序全部 HIT GOOD TRAP。前四个程序验证 24 次非法指令、mret 和最终目的寄存器。其余程序包含合法四模式的 128 种寄存器组合、分支切换、普通 RVV。程序合计提交 26050 条。未统计实际分支冲刷次数。原始日志在 [regression](logs/regression)。本轮修复版使用与原表 45 个配置值完全一致的编译默认值。

## 软件与质量

```bash
bash round2/replay.sh
# 在新工作区用该命令输出的目录加载 inputs.sh
python3 -B round2/results.py matrices
```

重放生成第一轮完整模型和真实快照，以校准及筛选集重新生成分类头选择，要求与 [冻结记录](logs/choice.json) 一致。独立评估在 [holdout.log](logs/holdout.log)，重放不再运行该集。若使用不同实验目录，可设置 R2_HOST、R2_TRACE、R2_DEPLOY3、R2_WIDE、R2_INT4 和 R2_PDK。实跑的 [replay.log](logs/replay.log) 记录 15 项 NEMU 通过。功能验证不用于计时。

```bash
bash round2/run.sh round2/attn.py 8
bash round2/run.sh round2/attn.py 128
DUT="$d/build/emu" CYCLES=600000 LIMIT=4300 python3 round2/limited.py bash round2/run.sh round2/matrices.py
CYCLES=1050000 LIMIT=6600 python3 round2/limited.py bash round2/run.sh round2/forward.py dense 2
CYCLES=1050000 LIMIT=6600 python3 round2/limited.py bash round2/run.sh round2/forward.py mixed 2
CYCLES=1050000 LIMIT=6600 python3 round2/limited.py bash round2/run.sh round2/epilogue.py dense 2
```

- 默认使用原版 emu，显式设置 DUT 才切换仿真器。全模型为相同公共内核，依次运行标准 RVV 和 ACC。以 BOS 1 自主反馈，计时包含 Argmax，外部检查每步 512 项 logits。两步测量不代表稳态。历史测试是固定两个输入、交错三轮、取中位，日志在 `results/stage4/rvvquant-final/run.log`。
- 第一层首个头使用 Host 128 步逐字节复核轨迹，第二次交错测量 QK、指数求和、Value 的周期合计在长度 8 从 943 到 515，长度 128 从 8871 到 4208。两个 K 布局已预排，未含缓存写入。两次测量均保留在 [长度 8](logs/attn8.raw) 和 [长度 128](logs/attn128.raw)。
- [完整矩阵](logs/matrix-summary.txt) 为第一层 Q/K/V/O/W1/W3/W2 和最终分类头，输出补齐至 8 行，INT32 逐项核对。每行两次数据分别为正反遍历，不做冷暖混用的峰值宣传。[W1 首次消融](logs/w1.raw) 的编号 0 至 12 对应 rv_8、rv4_8、rv_16、rv4_16、base_8、pre_4、pre_8、pre_16、batch_8、pair_8、pipe_8、u2_8、dot_8。rv4 为 K 展开 4，pair 使用 128 位加载和滑动分离两个输出权重。
- 分类头基于校准 Hessian 补偿与概率加权重建误差，按 8 行排序，以 10 字节记录存储每对稀疏行的每个 K8 块。筛选 323 个参考位置，最终冻结 8 块共 64 行，其余保持 Dense。独立 24 个提示词 1604 个参考位置，Top-1 从 97.82% 变为 97.57%，余弦 0.999947 到 0.999132，参考轨迹 NLL 0.622919 到 0.624858。未测独立语料 PPL。含块索引 64 B、权重与缩放共 275904 B，相对 Dense 节省 1472 B。[单布局裸机验证](logs/single2.log) 的二进制净省 1424 B，未计运行时 BSS。

## 两步完整前向

命令 `python3 -B round2/results.py feedback dense mixed epi` 会验证 Difftest 标记、通过标记和预测 Token，再提取绝对周期。[汇总](logs/feedback-summary.txt) 和各自的原始日志分别保留。

| 同模型比较 | RVV 周期 | ACC 周期 | 同版比值 |
|---|---:|---:|---:|
| 历史固定输入，首轮 | 608350 | 301968 | 2.015× |
| 历史固定输入，三轮中位 | 570560 | 294537 | 1.937× |
| [Dense 两步反馈](logs/feedback-dense.raw) | 556631 | 300849 | 1.850× |
| [分类头混合两步反馈](logs/feedback-mixed.raw) | 559928 | 305121 | 1.835× |
| [Dense 公共 RVV 反量化两步反馈](logs/feedback-epi.raw) | 558058 | 296654 | 1.881× |

新测量均先执行 RVV，后执行 ACC。输入 1、403 对应输出 403、407。历史程序每位置打印并与 Python 参考比较，新程序在计时外逐项核对 Host logits、最后统一打印。冷启动及顺序影响不能由一次运行消除。公共反量化减少 ACC 4195 周期，RVV 增加 1427 周期。使用同一组公共优化后，混合方案比首个 Dense 方案多 4272 周期。没有达到 2.5×，继续保留历史报告基准。

## 数据通路与能耗

```bash
python3 -B round2/wide.py 128
python3 -B round2/wide.py 16384
# 将输出的首行目录赋给 R2_WIDE，新的网表用于下面的独立通路实验
python3 -B round2/stream.py 2
python3 -B round2/stream.py 128
python3 -B round2/energy.py 8
python3 -B round2/energy.py 128
python3 -B round2/precision.py 256
python3 -B round2/precision.py 16384
# 设置 R2_INT4 指向新输出目录，前两种折叠设计完成综合后可运行
python3 -B round2/precision_sta.py
python3 -B round2/w4.py
```

[独立算术 RTL](logs/wide) 以 Python 整数模型核对 16384 组四模式，非法只查标志。种子 20261220。16 路方案稀疏时将 8 组掩码放在激活高位，权重占满另一个 128 位输入。软件打包、VRF、访存和调度成本未纳入。下表来自[综合及 STA](logs/wide.log)和[组合门级活动](logs/stream128.log)，10 ns 输入拍，每组为 K16 的 2 行 Dense 或 4 行 Sparse，128 个连续任务、两组预热，测试台按拍回送并核对部分和。单元无流水寄存器，不推算整核发射间隔。

| 设计 | 乘法器 | 面积 µm² | 最大延迟 ns | 输入拍 | Dense pJ/组 | Sparse pJ/组 |
|---|---:|---:|---:|---:|---:|---:|
| 当前 | 8 | 5347.398 | 3.1926 | 512 | 32.276 | 35.516 |
| 双 4 | 8 | 5169.444 | 2.1329 | 512 | 34.046 | 34.177 |
| 双 8 | 16 | 10698.786 | 2.7764 | 256 | 35.006 | 36.444 |
| 单 16 | 16 | 10567.116 | 3.4053 | 256 | 32.052 | 35.680 |

[多精度算术](logs/precision) 将一个 INT8 权重分为两个有符号半字节，通过补偿低半字节的符号位或拆出 bit3 来还原 INT8 乘积。独立选择 A8W4 时分别归约高低半字节。16384 次 INT8 对照及 8192 次 A8W4 通过。两种折叠实现面积分别为 6560.092 和 6678.196 µm²，增加独立乘法器的对照在 ABC 映射时超时。[分模式 STA](logs/int4sta.log) 和[质量筛选](logs/w4.log)显示五个按行 INT4 候选均未通过，停止部署探索。未新增指令。

[完整 VIAluFix 门级实验](logs/power128.log) 复用了原 ACC、仅修复、含修复的隔离版网表。相同 100 MHz、4 预热、128 测量、种子 20261128、VCD 全注释，Dense 分别为 53.567、53.670、52.698 pJ/任务，Sparse 为 57.500、57.621、56.918。隔离使动态功耗分别从 4.126 降至 4.033、从 4.524 降至 4.456 mW。仅计算零延迟模块活动，未计全核、布线和毛刺。隔离版没有替换修复版。

## 模块物理实验

使用 OpenROAD 26Q3 与 [Nangate45 平台文件](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/master/flow/platforms/nangate45)，[文件清单](pdk.sha) 用于比对。原综合 Liberty 与平台文件逐字节相同。仅包含 VIAluFix 信号网，未建立供电网与芯片级 IO 环。缺少 LEF 的 TAPCELL_X1 未使用。

```bash
bash round2/pdk.sh
# 将第一行路径赋给 R2_PDK
bash round2/physical.sh floor
python3 round2/limited.py bash round2/physical.sh route
# 将物理实验的目录赋给 R2_DB
bash round2/timing.sh global
python3 round2/limited.py bash round2/resume.sh
```

第一版直接常零网导致 DRT-0305，见 [首次记录](logs/physical.log)。在 [修订版](logs/physical2.log) 加入常量单元，密度 0.62、hold 余量 0.05 ns，插入 216 个时钟缓冲和 5624 个 hold 缓冲。核心区 140197.428 µm²，重载数据库后单元面积 59112 µm²。10 ns 约束，输入/输出延迟 0，5 fF 输出负载。[全局布线估计](logs/timing-global.log) Setup 和 Hold 最差裕量为 5.6535、0.0350 ns，TNS 均为零。其默认活动功耗与门级 VCD 不可混用。

[双线程详细布线](logs/resume.log) 从 `global.odb` 恢复，种子 0。初始迭代耗时 1:49:19，176500 项 DRT 违例，metal2 和 metal3 的 short 分别为 98823、54589。首个修复迭代至 10% 时停止，不能据此判断最终能否收敛。未得到完整详细布线、SPEF、后布局 STA 或物理签核结果。后续优先检查低层拥塞分布、引脚可达性、布线容量和 hold 缓冲分布。原始数据库保存于工作区 `r2phys.qlJkKUmX`。不建议直接重复原参数的长任务。

## 结果归档

[实测图表](measurements.png) 由 `python3 -B round2/plots.py` 读取归档原始日志生成。图 C 的虚线为相对稠密余弦下降 0.001 的门槛，筛选时另外预留 0.00025。图 D 中方块为 16 乘法器，圆点为 8 乘法器。用 `sha256sum -c round2/archive.sha256` 核对文本、原始日志、图片和源码。大型网表、数据库、VCD 和仿真器保留在工作区，位置见 `FINAL_OPTIMIZATION.md` 和日志首行。正式报告及 PDF 未在这轮重新生成。
