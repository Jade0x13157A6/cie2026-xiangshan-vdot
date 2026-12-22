# 第七轮可配置点积候选与部署决定

**部署保持 A**。第五轮双八 + zero 与原有五指令补丁链继续冻结。B 只保留为源码集成候选，未建立新的可部署冻结目录。2026-12-22 本地 main 基准 c9ea86b，候选身份以 data/candidate.json 为准。

## 指令约定

VDOT16.VV vd, vs2, vs1 使用 OPIVV，funct6=110100，vm=1，funct3=000，opcode=1010111。匹配值 0xd2000057，掩码 0xfe00707f。源编号在 [24:20]、[19:15]，目标在 [11:7]。本地 Rocket 的 849 条 BitPat 以及 NEMU vopivv 表只有这一条命中，vm=0 不匹配。使用本地保留空间，未取得标准编码分配，后续更新上游应复查。未复用旧 VDOT 的 VL 含义。

目标为 VLEN=128，向量可用，合法 vtype，SEW=8，LMUL=1，实际 VL=16，vstart=0。每个源按 [8i+7:8i] 解释有符号字节。两个寄存器各有 16 个独立元素，先读后写，允许任意重叠。无掩码及尾部元素，vma、vta 不影响打包。非累加，低 32 位为两补码点积，高 96 位全零。范围 [-260096,262144]，各八项分别符号扩展至 32 位后相加。非法配置包括 VL=0、非零 vstart，要求非法指令陷阱，mcause=2，mepc 指向故障字，mtval 为故障字，禁止提交 vd 或改写向量配置。vm=0 经普通非法编码路径。以上为待整核验证的契约。

- Rocket 追加模式，Yunsuan 增加六位内部操作号 61 及类型。算术落在香山 VIAluFix 包装层。VecDecoder 采用原 VDOT 的 OPIVV 路径，非累加不增加旧 vd 依赖。原 DecodeUnit 的 ACC 依赖判定不变。
- 上半乘法器改选独立高八字节或双八共享低字节。单十六复用低路累加器合并两个有符号和，双八保持独立模 2^32 累加。只增加模式选择及对应的 RegEnable 控制，不新增流水级、RF 端口或写回预约。CSR 的故障字旁路覆盖新编码。未实测时序、吞吐和旁路。
- NEMU 在原 vdot helper 最前分流新编码，校验后先读完 16 对再写满 16 字节。没有改动旧指令、CSR 比较或 Difftest 选项。

## 检查点与边界

[增量覆盖](data/coverage.csv) · [编码](data/encode.log) · [轻量验证](logs/light2.4pHCJ6wA/log) · [温控记录](logs/compile.WunvAki5/guard.jsonl)

- 检查 8 个相关输入与 R5 public-pair.json 一致，4 个增量补丁在独立副本应用后与 8 个候选文件逐一相符。
- 同一批 40 组输入含 32 组合法、8 组非法，随机种子 7。Host 抽取实际新增 C 分支，用模拟寄存器和异常接口检查。独立 SV 指令控制模型驱动 R6 ByteCore，另测 vm=0 及六模式切换。不能相加为 80 个独立场景。首轮仿真因 %h 将 0x 中 x 读作未知位而失败，改为无前缀的十六进制输入后通过，算术与期望值未改。
- tests/main.c 已重生成并交叉编译至可重定位目标，含 17 次向量结果检查和 9 个预期异常，尚未链接运行。对旧五指令及普通 RVV 的补充复用 R5 transition.bin。分支路径未证明发生预测错误。
- 21:03:13 至 21:04:56 CET，单任务 -j1，初始 DUTY=.12，三次 hold 后 BLOCK，退出码 3。最后 hold 92°C，AC 在线，99%，可用内存 6172 MiB。历史全核 lower / Verilator 峰值约 7.3 / 10.1 GiB，另需保护余量。中断在 NEMU decode.c，已有 .so 来自旧版，禁止作为候选使用。未做 Scala 编译、实际 VIAluFix 展开、整核构建、Difftest、PPA 或可选 INT16 综合。
- [性能](data/perf.csv) 使用 R5 evidence/results.csv 和 evidence/perf/alternate-04-zero.log。历史 375182 / 166330 = 2.255648×，双八 84750 条，Token 403、407。R7 无周期、minstret、logits 或 Token 实测。[模块 PPA](data/ppa.csv) 取 R5 data/mapped.csv 与 evidence/map 的两份 STA 报告，Nangate45、10 ns，arrival 和含 setup 的周期减裕量分列。R6 的 +4.40% 限于独立算术。不得推算 B 的完整模块或整核面积。

## 恢复与补丁顺序

从仓库 experiments/finals 执行。仅检查归档与现场，无重载。

```bash
(cd round7 && sha256sum -c SHA256SUMS)
cat round7/logs/compile.WunvAki5/{status,BLOCK}
tail -3 round7/logs/compile.WunvAki5/guard.jsonl
```

轻量回放使用已有两棵 R5 源码，或把 X、N 改为公开链生成的 pair 树下的 XiangShan、NEMU。仅复制 8 个文件到新日志目录。

```bash
bash round7/launch.sh light env X=../../../r3core.nf7hgw5e N=../../../r3ref.al1h9bqm bash round7/tests/light.sh
```

正式部署仍按 ../round5/README.md 和 run.sh。B 的可移植增量入口如下，前半为 R5 既有公开上游、base、precision、dual 链。后半按 rocket-chip、yunsuan、xs、NEMU 顺序应用 patches/。本轮仅回放后半受影响文件。不能对同一目录重复应用。

```bash
dest=$(mktemp -d "$PWD/../../../r7replay.XXXXXXXX")
python3 -B round5/clean.py ../../../xs-env "$dest/pair" pair --hardware
python3 -B round7/apply.py "$dest/pair"
```

以下仅供下一次授权且资源恢复后使用。本地中断现场为工作区 r7core.ENpilRWP，data/work 是本机指针。check.sh 和 compile.py 使用该副本的编译缓存，禁止指向 R5。先看 guard 记录，禁止自动重试。仅构建成功后用新 .so 分别跑两个独立 NEMU 来宾。

```bash
W=$(cat round7/data/work)
bash round7/launch.sh compile_resume env R7="$W" DUTY=.08 WALL=900 python3 -B round7/guard.py bash round7/check.sh
# 上一步 status=0 并核对新库后逐个运行，等待各自结束
bash round7/launch.sh guest env R7="$W" python3 -B round7/tests/nemu.py round7/tests/main.c
bash round7/launch.sh legacy env R7="$W" python3 -B round7/tests/nemu.py round5/src/transition.c
```

后续仍需在生成的 VIAluFix 上核验模式、合法性和结果，再按 R5 的 KunminghuV2Config 流程集中构建一次。将 tests/main.c 与 R5 src/Makefile 放入独立 AM 应用目录，以 ARCH=riscv64-xs 构建。用新 emu 和新参考库先测该程序及 transition.bin，保留完整 CSR 比较，最后按 R5 diff.sh perf2 zero 仅冷启动一次。完整 VIAluFix 须按 R5 map.py 同约束补测。上述均未执行，不以任何旧模拟器替代。
