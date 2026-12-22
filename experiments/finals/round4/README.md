# 山海核 · Stories260K 推理部署与性能归因

项目根目录保留原工程。此处从 `experiments/finals` 运行，硬件基线、五条指令规格和补丁见 [双八架构记录](../round3/README.md)。使用 main c9ea86b0604b302fc23fd098736c9d8732d1e6cb 上保留的工作树，源码另有校验清单。模型和精度沿用原 Dense INT8 路径，点积为独立 INT32 累加，反量化和非线性计算为 FP32。未增加硬件或修改异常语义。

## 部署结论

推荐双八 VDOT2ACC.VV 配合 [常驻激活内核](shanhai_gemv_f32.h)。两步累计 166,330 周期，强 RVV 为 375,182 周期。使用同一时钟条件，周期比为 **2.255648×**。三轮均为相同种子、相同输入的确定性复跑。单一 BOS 序列不代表其他提示词或长上下文的提速。

![完整前向和注意力快照](performance.png)

| 同一公共版本 | 轮数 | 周期 min / med / max | minstret min / med / max | RVV 周期比 |
|---|---:|---:|---:|---:|
| 强 RVV · rv2 | 3 | 375182 / 375182 / 375182 | 158795 / 158795 / 158795 | 1.000000× |
| 历史 DenseACC · old | 1 | 269957 | 311979 | 1.389784× |
| 优化 DenseACC · swg | 1 | 249221 | 229739 | 1.505419× |
| 原双八内核 · u16 | 1 | 169295 | 112519 | 2.216143× |
| 常驻激活双八 · zero | 3 | 166330 / 166330 / 166330 | 84750 / 84750 / 84750 | 2.255648× |

[逐位置结果](logs/windows.csv) · [汇总](logs/results.csv) · [镜像与构建参数](logs/freeze.ktOOGuGh/perf2/manifest.json) · [交替队列](logs/alternate.zzsKF9BV/worker.log) · [早期五档实验](logs/stage.csv)

- 最终五档均在同一双八整核 emu 上运行。相同 AM 程序只链接一次，代码、输入、参考、数据地址和控制逻辑一致。校验时保守遮住 4 B 选择器和 36 个矩阵的 263168 B 物理排布。切换方案只改选择器和权重排布。执行开始前选定函数表，连续两次前向之间不重启。每次启动独立进程，种子 0，无预热、无快照恢复，全程 Difftest。访存行为受实现影响，没有假定运行中命中率相同。
- 从 Token 1 开始，前向包含词嵌入、5 层、最终归一化、分类和 Argmax。下一位置读取真实 Argmax。每位置按原顺序读 minstret、mcycle，前向结束读 mcycle、minstret。检查 512 个 logits 和 Token 在计时外，位置间检查留下相同访问顺序。两个窗口求和。正文的三轮只取交替队列，额外的筛选窗口仍在 CSV。主机温控暂停影响墙钟，不加入模拟周期。
- 冻结原镜像分别实测 RVV 553235、u16 222257 周期，和原始记录一致。新版本分别少 178053 和 55927 周期（32.18% 和 25.16%）。这组跨版本差额包含公共算子、地址布局、内核及编译变化。控制这些因素后，常驻双八相对 u16 少 2965 周期（1.75%），minstret 少 27769（24.68%）。不能用旧 RVV 除以新双八。历史内核行使用当前公共代码。
- 按 375182 周期固定分母，要超过 2.5、2.7、3.0 倍分别最多用 150072、138956、125060 周期，尚需节省 16258、27374、41270 周期。后两项需要明显大于本轮 GEMV 调度增益的改善。若同时加快 RVV，目标还将变化。目前没有支持 3.0 倍的应用证据。

## 从完整前向定位瓶颈

[逐位置和合计，包含指令数、分摊周期和比例](logs/profile.oxDRM8zM/profile.csv) · [对齐检查](logs/profile.oxDRM8zM/parse.log) · [观测补丁](reference/observer.diff)

![两种起始内核的提交归因](logs/profile.oxDRM8zM/profile.png)

`trace.sh` 在副本中只改主机观测点，两个 VSimTop__ALL.a 的哈希相同。Difftest BASIC 没有可用的 DUT PC 字段。每个周期记录参考机组首 PC、提交槽位、nFused 和周期。相同 RAM 另用 NEMU 从 flash 调 main，回放指令顺序。按 nFused+1 展开，双八 36841 和 RVV 83907 个提交组边界全部匹配。按 ELF 函数和矩阵调用顺序分配每一条动态指令，分离 KV 读取 PC、追加循环、矩阵调度和其他控制。没有双计矩阵和反量化。带观测器的计数与冻结镜像相同，正式交替用原版 emu。

以提交组间隔均分给后一组指令，末边界差额记在窗口末项。两步 u16 提交跨度 222137 周期、124968 条，RVV 553115 周期、251340 条。两者各比程序计数少 120 周期、41 条，来自读数和提交边界不同，未强行摊平。CSV 占比以对应提交跨度为分母。这是对完整前向的互斥归因估算，指令数来自回放。组内乱序重叠、访存等待和跨算子依赖会改变归因，KV 行不能解释为独占存储延迟。算子内地址更新计入相应算子，未测逐拍端口占用、缓存未命中或独立 RAW 停顿。

RVV 八个矩阵内核合计约 425773 周期（76.98%），双八约 94852（42.70%）。双八的 SwiGLU 39357、RoPE 22065、量化 21481、RMSNorm 12001、反量化 11099。残差约 1022，KV 追加约 784，优先保留其现有形式。以上为起始版本的分解，不能当作新版本各项周期。

## 工程与消融

[真实激活的算子](logs/ops.csv) · [量化](logs/narrow.csv) · [双头快照](logs/heads.csv) · [八头快照](logs/short.csv) · [W1](logs/fusion4.csv) · [W2](logs/fusion6.csv) · [矩阵常驻](logs/resident.csv) · [动态指令与访存](logs/traffic.csv)

1. 公共代码在 RMSNorm 写回和 SwiGLU 写回时收集最大绝对值，尾部用未扰动策略。Q/K/V 复用一次量化，W1/W3 同样复用。激活尺度仍为 FP32 的 max(mx/127, 1e-12)。对有限输入及真实 mx，两个除法的舍入误差不足以让商从 127 跨到 127.5，极小值另有尺度下限。RNE 直接窄化到 INT16 再取低字节，保留精确除法。64 元素按四个 m4 同时加载，172 尾块走动态 VL。64/172 两组中位从 251/494 到 146/430。m8 为 192/457。测试含半整数、零和极小值。
2. RoPE 用 m2 邻位 gather 和正负正弦，位置零验证旋转表为恒等。原始、m2、m4 中位分别 2299、348、463。SwiGLU m4 保留相同指数多项式与浮点运算顺序，中位 3905→2127。双 m2 为 2172。均为第一层第二位置的独立窗口。RMSNorm 保持有序归约，未引入快速倒数或近似平方根。
3. K 沿时间以 8 为一块，V 保持特征连续。长度 1 沿用直接取 V，2–8 用 [across.h](across.h)，QK 沿时间、Softmax 沿 8 个头、Value 沿特征，仍按每头时间顺序累加。9 起用 [pair.h](pair.h) 让两个查询头共享 K/V，Softmax 分组展开且有序求和。2/4/6/8 的八头 ABBA 中位从 2193/2270/2362.5/2426.5 到 990/1347/1718.5。另一个实验仅取两个查询头，8/16/32/64/128 从 876/1336/2338/4359/8402 到 642.5/898.5/1642/3094/6030。快照来自标量反馈的第一层，先追加再开始计时，以上均不包含写入。未运行长上下文整核。
4. [resident.py](resident.py) 每矩阵一个函数，K64 令 v0–v7 保存 8 段激活，v8–v15 存八条独立双累加链，v16–v23 和 v24–v31 交替加载连续权重，每段 8 条点积，每条链间隔 7 条其他链点积。用 e32,m8 清零组，切回 e8,m1,VL=8。用 vslideup 重排并按原顺序转换、乘行尺度、乘激活尺度，只写有效行。K176 使用双段展开，逻辑 K172 和 172 行都补至 176。汇编内无向量栈溢出。vset 类从 444 增到 899 次，16 行块共 222 个。旧内核的反量化在函数外，新内核的尺度加载和存储已计入。每位置 2056 条权重整组加载均保留，激活加载 2056→688，向量写 1776→222，不能按指令数直接推导 DRAM 字节。没有声称测得真实端口冲突率。
5. 标准 RVV 同步融合反量化，采用八组加载、符号扩展、两条独立 vwmacc 链后整数相加。W1 同布局正反次序 rv1 为 5985/5751，rv2 为 5414/5270，W2 为 5766/5672 对 5244/5132。INT32 范围容纳全部模型点积，整数分组不改变 FP32 表达式。常驻激活 W1 逐寄存器清零 1499/1480、组清零 1440/1396。fu8、fu4、fu64、rvf 等探索的正反样本均保留。首个访问某布局的窗口受冷缓存影响，未把微测比值套入全模型。
6. [导出接口](shanhai_gemv_f32.h) 要求 VLEN=128、向量与浮点已使能、vstart=0、RNE，标量调用约定。权重用 `python3 -B round3/export.py --pack ROWS K INPUT OUTPUT` 从逐行 INT8 打包，激活补零到 16 倍数。头文件使用相同寄存器序列，输入维度取实际 K。独立 NEMU 的 [12 个边界形状](tails.py) 另用行主序整数参考和写入哨兵，未将它们计作整核测试。

## 资源与选型

复用已冻结的[完整 VIAluFix 综合与门级活动](../round3/README.md)。硬件、网表和约束无改动。Nangate45 typical，10 ns 时钟，5 fF 负载，单实例、布局前、零延迟 VCD 活动，双行致密实验为 128 组，种子 20261222。

| 版本 | 面积 µm² | DFF | 全局 setup 裕量 ns | 点积端点裕量 ns | 双行稠密 pJ | 稀疏 pJ |
|---|---:|---:|---:|---:|---:|---:|
| 八乘精确异常修复版 | 53507.230 | 1375 | 6.2418 | 7.1344 | 100.9754 | 57.6212 |
| 双八 | 58136.428 | 1407 | 6.3964 | 7.1049 | 79.0515 | 59.3751 |

双八面积增加 8.65%，双行稠密单位任务总能耗估算降低 21.71%，原稀疏任务能耗约增 3.04%。稀疏指令保持兼容，本轮未改模型稀疏率。低面积备选在[实际八乘修复版整核](logs/eight.jLWcikro/01-swg/run)上运行同一个 swg 镜像，程序计数与在双八上使用旧指令一致，249221 周期、229739 条 minstret。该仿真器沿用缺少 constantin.txt 时初始化为默认常量的行为，并保留警告。按同一时钟，模型两步吞吐除以单实例模块面积的代理比为 (249221 / 166330) × (53507.230 / 58136.428) = 1.379×。模块时序不能说明整核频率，代理比不包含整核面积。旧任务的能耗估计不能当作新软件的实测推理能耗。未进行详细布线、签核或实芯片测试。

## 复现和续跑

在冻结工作区的副本上操作。原始记录中的绝对路径属于本机。基线和模型路径由 round2、round3 的日志解析，异机先还原依赖。离线检查只需 Python 3 和本目录归档。下列命令从 `experiments/finals` 运行。

```bash
export PYTHONDONTWRITEBYTECODE=1
python3 round4/verify.py
sha256sum --quiet -c round4/archive.sha256
bash round4/monitor.sh
python3 round4/export.py | cmp - round4/shanhai_gemv_f32.h
python3 round3/nemu.py round4/tails.py
python3 round4/decode.py
```

正式性能复现实验可直接用冻结镜像。依次运行，等待每个 tmux 目录 status=0。每次 launch 都创建新目录，不覆盖已有实验。原命令在各目录 exec 中，后台任务写入 worker.log 和 worker.pid，模拟器另记 command、pid、images.sha256、state.log、run、exit 和 PASS。目录名末尾由 mktemp 生成。若队列中断，先检查 PASS、命令与镜像哈希，用 series.py 仅传入剩余模式。跨目录续跑须按原顺序合并检查，不能将部分队列当作三组。

```bash
d=round4/logs/freeze.ktOOGuGh/perf2
bash round4/launch.sh select python3 -B round4/series.py "$d" zero u16
bash round4/launch.sh controls python3 -B round4/series.py "$d" swg old
bash round4/launch.sh alternate python3 -B round4/series.py "$d" rv2 zero rv2 zero rv2 zero
bash round4/launch.sh eight python3 -B round4/fallback.py "$d"
bash round4/launch.sh greedy python3 -B round4/finish.py round4/logs/select.G1rgBvAm generate
```

重新生成时，先用 oracle.py、samples.py 在新工作区记录参考路径。保留归档中的同名文件。下列构建可用当前参考复现，手工排队时避免并发重载。主机监测依赖本机 ACAD、BAT1、x86_pkg_temp。断电、放电、容量净降超过 1 个百分点或可用内存不足 2000 MiB 时暂停仿真。早期 runner.initial.py 温度阈值为 93/86℃，后续 runner.py 收紧至 91/84℃，一次温度读数可以超过阈值。低占空比队列只在主任务未结束时限制运行。没有修改系统电源、风扇或温控。

```bash
opt=rg2,sw4,peak,pair,align,identity,n4,heads8
bash round4/launch.sh freeze env R4_DEPLOY=1 python3 -B round4/cool.py round4/prepare.py 2 "$opt"
python3 -B round4/replay.py round4/logs/freeze.ktOOGuGh/perf2 zero
python3 -B round4/replay.py round4/logs/freeze.ktOOGuGh/perf2 rv2
for i in 4 6 1 0 2 3 5 7; do
  python3 -B round3/nemu.py round4/fusion.py "$i"
  python3 -B round3/nemu.py round4/resident.py "$i"
done
bash round4/launch.sh tests python3 -B round4/micro.py ops fusion,4 heads fusion,6 resident,4 resident,6 narrow short
python3 -B round4/profile.py round4/logs/profile.oxDRM8zM preview
```

从头采集时先用 build.py 通过 launch 生成观测器，在副本中将 logs/trace.log 指向 observer/run，并用 pcs.py 为两档生成 PC 序列。再用 launch 运行 runner.py，成功后 profile.py 不加 preview，plot_profile.py 读取同一新目录。PC 标注绑定冻结 ELF，不适用于重新排布代码的其他版本。bench.py 的参数为新 CSV 路径和微测子目录列表。ledger.py 汇总本轮固定路径，使用新目录时修改顶部的运行目录映射，输出采用独占新建模式。AM 的 build.log 或 build-前缀日志保存源码哈希和工具版本。

### 排除的方案与工程记录

- 旧 u16 在统一公共代码下的周期已很接近新调度。单看动态指令减少会高估部署增益。双八不增加更多乘法器，保持第三轮已验证 RTL、NEMU、异常与旁路。
- 8 行块、拆分权重、未常驻的反量化融合、rv1、宽 m8 量化、rg4、双 m2 SwiGLU 等候选的指令或周期未在代表形状上稳定胜出。没有为每个失败方案重复跑长序列。未展开 INT4、稀疏复筛、详细布线或 512 步仿真。
- [首次观测启动](logs/profile.iTPIfUNl/worker.log)早于可执行路径就绪。[矩阵首次编译](logs/mats.7WDaz3TB/worker.log)的客体里有未用函数和数组，第二次删除数组后 [切片索引失效](logs/mats.FRHof8Zb/worker.log)，修正后 [两项通过](logs/mats.f4Ag7MCq/worker.log)。早期量化微测的 sqrtf 声明缺失、分数数组重名和 AM 回放缺失路径的失败分别保留于 max-nemu.log、model-pilot.log 和 first-am.log，均未纳入性能数据。

## 自主反馈和验证边界

[逐位置输入、输出与计数](logs/feedback.csv) · [解码记录](logs/decode.log) · [整核 6 步](logs/greedy.K1xWZqtl/steps6/01-zero/run) · [整核 16 步](logs/greedy.K1xWZqtl/steps16/01-zero/run)

- 标量 Host 生成 128 个位置的 INT8 模型参考，全部 logits 与已有两个版本逐字节相同。首个输入为 BOS 1，没有教师强制。参考数据保存在 reference。独立 NEMU 的 AM 回放入口使用单独的 flash 调用 main，绕开缺少的 UART 外设，保留计时窗口及 RAM 二进制不变。
- 新版 rv2、zero 各自在独立 NEMU 完成 6、16 步。每位置检查完整 512 项 logits 和五层所有已有位置的 K/V 字节。计数确认长度 2–8 每步调用 across 五次，长度 9–16 每步调用 pair_heads 二十次。真实整核分别用 zero 的 6、16 步镜像，原 NEMU Difftest 全程启用，客体每位置逐项检查 logits、Argmax 和五层新追加的 320 个 K/V 浮点数，两个镜像都 GOOD TRAP。没有宣称 RVV 也完成了整核 16 步。
- 6 步计时窗口合计 471708 周期、262476 条 minstret。16 步合计 1326517 周期、784902 条 minstret。校验代码、镜像布局和步数与正式两步不同，单独记录。长度 8 到 9 从 78273 变为 87376 周期，同时改变了上下文和调度策略。后续可在 9–16 长度先测两个 8 时间块的跨头实现，不能仅凭相邻位置归因。
- 16 步输出 `403 407 261 378 432 383 286 261 376 298 315 421 395 317 426 338`。用模型自带 tok512.bin 解码为 “Once upon a time, there was a little girl named Lily. She”。这是单一贪心样例。未据此推断独立语料质量，也未做 512 步整核推理。
- 原始运行一共 28 个整核 Difftest 成功日志，含 2 个观测回放、8 个微测程序、5 个早期筛选、4 个冻结筛选和对照、6 个交替窗口程序、2 个多步程序和 1 个八乘互验。独立 NEMU、Host、编译和提交包数量没有并入。未运行新的形式化证明。1840 项仿真与观测构建状态采样均为接电、充电或满电，最低可用内存 6720 MiB，温度采样最高 99℃。运行结束无遗留 emu。保留温度保护，后续任务不应按峰值温度推断可连续满负荷运行。

## 冻结和回退

第三轮回退点为工作区 `r4base.hPnl0dHJ/tree`，清单 13906 项。进入该目录运行 `sha256sum --quiet -c ../files.sha256`。恢复时在单独的工作区按相对路径取用，不覆盖任何现用文件。第四轮的镜像、源码、原始日志、参考、图和校验脚本均在 round4。校验清单由 `bash round4/record.sh` 在全部退出后一次生成。历史记录未删改。远程、正式报告和提交包未更新。
