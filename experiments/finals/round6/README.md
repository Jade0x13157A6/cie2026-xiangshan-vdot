# 山海核 · 可配置点积独立实验

2026-12-22，主仓 main 基准 c9ea86b0604b302fc23fd098736c9d8732d1e6cb。部署仍用第五轮双八 + zero。**建议只把 P0 列入后续整核集成评审**。P1 和 P2 作为独立研究成果。未将本轮候选用于推理、物理实现或比赛性能数字。没有改动第五轮冻结树。

![配置框图](architecture.svg)

## 模块与语义

[INT8 RTL](rtl/byte_core.sv) · [混合精度 RTL](rtl/multi.sv) · [参数化顶层](rtl/span.sv) · [冻结输入核验](logs/frozen.log)

取第五轮 FastSel、19 位 CSA4、两组八乘归约和双 32 位加法器的等价算术结构，用同一 Dot 接口重写三档独立对照。KIND 0 为八乘，1 为双八，2 为可配置 INT8，3 为额外八个 INT16 乘法器的独立对照，4 为分两拍复用的多精度候选。KIND 0 仅支持 0–3，1 支持 0–4，2 支持 0–5，3 和 4 支持全部。KIND 是构建参数，mode 是逐请求输入。

| mode | 项目 | 读取 | 有效结果 |
|---|---|---|---|
| 0 | A / VDOT | x、w 各低 8 字节 | 单 INT32 |
| 1 | Sparse | x 低 8 字节，w 低 8 字节及掩码 | 两路各 4 积，INT32 × 2 |
| 2 | DenseACC | A 加旧 vd 低字 | 模 2³² |
| 3 | SparseACC | 1 加旧 vd 两个字 | 独立模 2³² |
| 4 | C / VDOT2ACC | x 低 8 字节共享，w 两排各 8 字节 | 双 INT32 独立融合累加 |
| 5 | B / 单十六 | x、w 各全部 16 字节 | 单 INT32 |
| 6 | INT16 | x、w 各 8 个有符号半字 | 单 INT64 |
| 7 | INT16 ACC | 6 加旧 vd 低 64 位 | 模 2⁶⁴ |

字节 0 在最低位。稀疏模式按 w[79:64] 四个半字节掩码升序选位，每组须恰有两位为 1。所有成功结果高位补零至 128 位。非法掩码或不支持的 mode 返回 error=1、数据为零。该返回仅为测试接口，整核若映射必须抑制非法写回。同步复位，req 与 ready 同时为 1 的上升沿接受请求，valid 表示输出可取，无输出反压。普通路径一次寄存，KIND 4 的 6/7 占两拍，第二拍 ready=0，内部保留首拍输入，不需要调用者保持数据。

A、C 使用低八激活，B 单独选择高八激活。仅 B/C 打开高乘法组的权重输入，其他 INT8 模式权重钳零，未测功耗。八积最大 +131072，需 19 位有符号；十六积最大 +262144，需 20 位。B 将两个 19 位结果分别符号扩展至 32 位，再借用低路累加器相加，避免先截断。C 的高低字无进位连接。

P1 [生成器](rtl/extend.py) 在同一 P0 代码上扩展乘法输入。令 x=xl+256xh，w=wl+256wh，低字节无符号、高字节有符号。第一拍同时计算 Σxl·wl 和 Σxh·wl，第二拍把 wl 换为 wh。两拍各得到 L+256H，最后将第二拍结果左移 8 位并加首拍与可选偏置。复用 16 个乘法位置，输入扩至有符号 9 位以表示 0–255，组和 20 位、拍结果 28 位。八个 INT16 乘积最大为 2³³，需要 35 位有符号结果。最终导出 INT64。共享方案额外保存 x、权重高字节、首拍部分和、偏置及 busy，RTL 状态合计约 285 位，综合可能优化。独立对照为 16 个 INT8 加 8 个 INT16 乘法位置。资源数量不能代替面积结论。

**ISA 边界**：本轮 mode 不对应新操作码。未改变已有五条的编码，未采用 VL 动态切换。原 Dense VDOT 的 e8、m1、vm=1 与 vstart≥vl 保持旧 vd 语义继续由原整核处理，其他四条要求 VL=8、vstart=0。独立输入不含这些 CSR、mask 或 tail 控制。VLEN 指物理向量寄存器位数，SEW 指元素位宽，VL 指有效元素数，LMUL 指寄存器分组。本轮 BITS 只表示算术输入位宽。

## 结果

[统一 PPA](data/ppa.csv) · [每模式吞吐及单位面积吞吐](data/rate.csv) · [P0 原始队列](logs/p0.5WdPUPg8/log) · [P1 原始队列](logs/p1.hz4yZEQ5/log) · [P2 原始队列](logs/p2.bSFywJi7/log)

| 独立 Dot | 标准单元 | 触发器 | 面积 µm² | 最大数据到达 ns | Setup 裕量 ns | 10−裕量 ns |
|---|---:|---:|---:|---:|---:|---:|
| 八乘对照 | 4988 | 66 | 6461.672 | 2.03912 | 7.92196 | 2.07804 |
| 双八对照 | 8943 | 66 | 10665.270 | 2.17406 | 7.79145 | 2.20855 |
| P0 配置 | 9113 | 66 | 11134.760 | 2.22738 | 7.73025 | 2.26975 |
| P1 独立 | — | — | — | — | — | — |
| P1 共享 | — | — | — | — | — | — |

Yosys 0.67+102、read_slang、ABC、OpenSTA 2.7.0，Nangate45 typical，BUF_X1 驱动，10 ns 时钟，输入输出延迟 0，输入跃变 0.05 ns，输出负载 5 fF。组合输入到寄存输出，含选择、错误标志和 valid。未加输入寄存器。10−裕量包含触发器时序要求。最差路径起于 w[72]、w[69]、w[68]，对应元数据选择输入，不能当作双八模式专属延迟。[八乘 STA](logs/p0.5WdPUPg8/map0/sta.log) · [双八 STA](logs/p0.5WdPUPg8/map1/sta.log) · [配置 STA](logs/p0.5WdPUPg8/map2/sta.log)

P0 相对双八新增 170 个单元、469.490 µm²（4.402%），FF 数不变。最差数据到达增加 0.05332 ns（2.45%），裕量减少 0.06120 ns。综合前乘法运算数仍为 16。B/C 饱和输入每拍各完成 16 积，C 产生两个输出，B 产生一个。按 100 MHz，双八 C 和 P0 C 的单位面积吞吐分别为 0.150020、0.143694 M 积/s/µm²。P0 对已有 C 的面积效率约下降 4.22%，收益在新增独立十六积能力。未计访存、发射、整核寄存器和旁路，不能把 4.402% 加到原 VIAluFix 的面积增幅上。

- **P0 完成**。各档 2293 请求，包括 245 定向、2048 固定种子随机。KIND 2 中 2194 个正常、99 个错误返回。每档含 22 个空拍。模式轮换覆盖正负极值、全零、两组不同激活、双通道回绕、合法和非法稀疏元数据。依据 Python 整数模型核对整个 128 位输出和握手。未做与原网表的形式化等价证明。
- **P1 功能完成，PPA 未完成**。同组 2293 请求各通过一次，2263 正常、30 个错误，其中 572 个 INT16 请求。独立/共享分别运行 2315/2887 拍。INT8 均为 II=1，INT16 从 II=1 变为 II=2，吞吐从 8 降至 4 积/拍。rate.csv 的固定频率换算是协议推算，P1 没有 100 MHz 时序通过证据。20:36:20 CET 独立阵列 [ABC](logs/p1.hz4yZEQ5/map3/map.log) 阶段采到 95–96°C、可用内存约 2900 MiB，[保护进程](logs/p1.hz4yZEQ5/guard.jsonl) 停止整组，退出 3。没有完成独立版映射，未启动共享版映射和双八条件路径复核，不推断面积节省。
- **P2 完成限定验证**。[Span](rtl/span.sv) 支持满宽 INT8 和 INT16 点积，统一符号扩展到 64 位。每次只接收一个作业。128/256/512 位各 40 个输入，每宽度两种策略，120 组、240 次执行通过。固定 16 个乘法位置串行处理 1/2/4 段，接收后等待 2/4/8 拍（INT8）或 3/6/12 拍（INT16）。并行复制 1/2/4 个顶层，等待分别固定 2 拍或 3 拍，额外汇总可能拉长路径。测试同时检查结果与等待拍数。未综合宽向量，未改香山 VLEN，也未测试任意 VL 或 LMUL。

每阶段先做短测，以上统计不叠加 pilot。各架构输入有重叠，不能相加宣称独立样本量。

## 后续集成清单，须另行决定

1. 保留 A 的既有五条 ISA 和整核验证版本。若实施 B，优先给单十六模式另行定义编码，先做标准 RVV 冲突检查，要求 e8、m1、VL=16、vm=1、vstart=0，其他配置精确异常，成功仅写低字并清零其余位。该配置仅为提议。
2. 修改 Rocket-chip BitPat、YunSuan 类型、VecDecoder、DecodeUnit、VIAluFix 和 CSR 故障字判断。B 读取完整两个 128 位源，无旧 vd 依赖，预计不需增加 RF 端口。复核实际 CertainLatency、唤醒和旁路。
3. 同步 NEMU、独立指令参考、内联汇编和打包。验证别名、RAW/WAW、零 VL、异常恢复及旧五条兼容，保留 CSR 比较。重新测完整 VIAluFix、STA 与需要单行长 K 点积的内核，再判断是否部署。整核成本未知。
4. P1 若有后续授权，先补齐同条件映射、时序和忙碌期背压/复位验证。整核还需处理中断冲刷、重放、两拍占用及写回预约。P2 保持算术研究。未实施 INT32、INT4、模型搜索、整核编译或物理设计。

## 复现及恢复

从仓库 experiments/finals 执行。需要 Bash、Python 3、tmux、Icarus、Yosys slang 和 OpenSTA。默认取同一工作区冻结目录的 Nangate45 Liberty，可设置 LIB 和 STA_BIN。每次启动自动新建日志目录，保存命令、PID、时间、状态、监控及源码 SHA。历史运行的脚本参数见各目录 command。恢复先读状态，避免复跑。以下首段只读。

```bash
cat round6/data/ppa.csv
grep -h '^PASS' round6/logs/{p0.5WdPUPg8,p1.hz4yZEQ5,p2.bSFywJi7}/log
cat round6/logs/{p0.5WdPUPg8,p1.hz4yZEQ5,p2.bSFywJi7}/status
```

下列是复现命令记录，不是自动队列。必须分别串行并检查温度、AC 和电池。本轮止于现有结果，P1 重载待另行授权。P1 可只用 test.sh 运行 RTL。multi.sv 已生成，如需重新生成请在新副本执行 python3 -B round6/rtl/extend.py。

```bash
bash round6/launch.sh p0pilot bash round6/test.sh 60 0 1 2
bash round6/launch.sh p0 env DUTY=.08 WALL=900 python3 -B round6/guard.py bash round6/stage.sh 2048 0 1 2
bash round6/launch.sh p1pilot env DUTY=.08 WALL=150 python3 -B round6/guard.py bash round6/test.sh 64 3 4
bash round6/launch.sh p1 env DUTY=.08 WALL=900 python3 -B round6/guard.py bash round6/stage.sh 2048 3 4
bash round6/launch.sh p2 env DUTY=.04 WALL=150 python3 -B round6/light.py
```

[测试生成器](tests/gen.py) 和 [逐拍检查](tests/tb.sv) 使用种子 20261222。P2 用 20261222+BITS。[统计脚本](report.py) 从既有日志提取指标，未完成项留空。finish.sh、pair_timing.py 为尚未执行的附加查询入口，不作为通过证据。
