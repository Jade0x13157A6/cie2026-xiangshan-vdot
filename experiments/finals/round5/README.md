# 山海核 · VDOT2ACC.VV 部署冻结版

本目录是独立入口，冻结对象为昆明湖 V2 双八 VIAluFix、五指令 NEMU、Stories260K Dense INT8 和常驻激活 zero 内核。低面积备选为修复版八乘与 swg。主仓基准为 main 的 `c9ea86b0604b302fc23fd098736c9d8732d1e6cb`，当时有本地修改。精确身份以文件清单、补丁和镜像为准。未新增指令。冻结软件与 RTL 不要求物理设计签核，[物理检查点和停止原因](PHYSICAL.md) 单独记录。

## 快速入口

使用 Bash、Python 3.11+、GNU coreutils。将工作目录切至本 README 的目录。输出必须是包外的新目录。命令不会清空旧结果。运行日志写入输出目录的 command、log、start、end 和 status。保留 Python 断言。

```bash
pkg=$PWD
out=$(mktemp -d)
bash "$pkg/run.sh" info "$out/tables"
bash "$pkg/run.sh" quick "$out/quick"
```

- info 仅读取结果表和覆盖矩阵。quick 校验本地冻结副本中的 archive.sha256，核对已存日志、源文件和镜像，重新导出证据表与 SVG。包中有 PDK 时按 Liberty 单元面积重算七档面积。不会启动仿真或综合。开发树可缺少本地独立副本的 runtime、pdk 和 archive.sha256。
- 独立副本包含相对路径 runtime，保留原始 x86-64 Linux 二进制。要求兼容的动态加载器、libsqlite3.so、zlib、zstd、libatomic、libstdc++ 和 libc。独立副本内置匹配的加载器和十项运行库。默认通过随附加载器和相对库目录启动，禁用旧 RUNPATH。可用 `bash run.sh linkage "$out/linkage"` 只检查依赖解析。不要直接在异机运行带原始 Nix 解释器路径的 ELF。异机构建以源码路径为准。reference 需要 riscv64-unknown-elf 工具。它在独立启动闪存中调用 main，停在 UART 前。frozen 使用整核 Difftest，耗时显著，按需运行。
- NOOP_HOME 指向新建输出子目录，双八加载 [45 项常量](reference/constantin.txt)。为复现八乘历史条件，fixed 仍使用编译默认值，对应[一致性记录](evidence/constants.log)。可用 EMU 和 NEMU_HOME 指定本次重建的模拟器文件与 NEMU 根目录。

```bash
bash "$pkg/run.sh" reference "$out/reference"
bash "$pkg/run.sh" frozen "$out/directed" pair transition
bash "$pkg/run.sh" frozen "$out/rv2" pair perf2 rv2
bash "$pkg/run.sh" frozen "$out/zero" pair perf2 zero
bash "$pkg/run.sh" frozen "$out/low-area" fixed perf2 swg
bash "$pkg/run.sh" frozen "$out/feedback" pair kv16 zero
```

上述是独立复现命令。新增 transition 只有 [NEMU 记录](evidence/transition-nemu.log)，没有本轮整核通过记录。原始生成器在 [src](src)，源级冻结 C 用 gzip 保存，含 36 份矩阵、量化尺度、参考数据、应用和多内核函数表。头文件 [shanhai_gemv_f32.h](src/shanhai_gemv_f32.h) 提供独立调用接口，使用 VLEN 128、e8,m1、RNE，保留非整倍数尾部。按行输入可用 `python3 src/export.py --pack ROWS K INPUT OUTPUT` 生成 16 行条带。

## 从公开上游恢复

可复用已初始化完整子模块的 xs-env clone。只要求 Git 对象存在，无须切换其分支或清理工作树。下列 fetch 仅用于新环境，涉及公开网络下载。实际完成的补丁实验使用本地 Git 对象按公开上游提交导出，没有联网重克隆。

```bash
bash "$pkg/fetch.sh" "$out/upstream"
bash "$pkg/run.sh" patch "$out/patched" "$out/upstream"
bash "$pkg/run.sh" build "$out/built" "$out/upstream"
bash "$pkg/run.sh" full "$out/full" "$out/upstream"
```

| 仓库 | 公开祖先提交 | 早期 VDOT 版本 |
|---|---|---|
| xs-env | bbb8a79e4940e3ad88ddcdd5ccb85c0f170d0e6e | 8ef5238fa7a7205270f85f5e43e36093b7a6a246 |
| XiangShan | 16ae9ddcda54fc9a2fddffad73174cf793ac7814 | 0255614d43bd9b141475792e12ae7638ede86291 |
| rocket-chip | bea0af5d855a871699b907c1988961141bbf28e7 | f97c8d0351b96e72022bf9c94aa8407b9c612240 |
| YunSuan | cadd3c2f43096e253d61296b33ac697be8354e29 | 92806d16e0ef9d08a278f748f48ac31b973d15d6 |
| NEMU | 53bcb5686f8fd05248ae98546b7dc04bdca1bbb0 | 8d313955ab3f2262c88fa1b1324f3bf2e792b181 |
| nexus-am | 086a238062fdfb3281b745a537b361983d0154b5 | 8540f6641aeacda8068ffa63c24f700b4d46b2c5 |

[机器可读版本锁](dependencies.json) 包含 difftest 等 12 个硬件依赖、softfloat、nanopb 及 [Nix flake](reference/flake.nix) 和 [flake.lock](reference/flake.lock) 的 SHA-256。xs-env 早期三次更改仅移动 gitlink，源文件由对应子仓补丁还原。各阶段的 git apply --check 和 apply 都从对应子仓根目录运行。

1. 读取 pins.json 指向的公开对象，核对 gitlink 并独立 git archive。按 XiangShan、rocket-chip、YunSuan、NEMU、nexus-am 顺序应用 [upstream](patches/upstream) 五份增量，恢复旧 VDOT 源文件。
2. 以相同顺序应用 [base](patches/base) 五份补丁，恢复既有四条指令。已含初版 VDOT 的本地历史可用 clean.py 的 --local 跳过第一组。
3. 在 XiangShan 应用 [precision.patch](patches/precision.patch)。这里得到固定八乘。
4. 双八再依次应用 [dual](patches/dual) 中的 rocket-chip.patch、yunsuan.patch、xs.patch、pair-nemu.patch，分别作用于对应子仓。保留原四条、旧 vd 依赖、异常路径和原写回端口。

[公开链日志](evidence/public.log) 包含双八 15 次和八乘 11 次应用。两份结果各有 20 个源文件。[双八终态](public-pair.json) 和 [八乘终态](public-fixed.json) 覆盖此前 [13 个直接比对项目](evidence/source-check.log) 和[新增 7 个 AM 文件](evidence/public-delta.log)。未把 20 个变更文件解释为完整上游仓库文件数。patch 只重建两个软件/补丁树。full 的 pair 另导出硬件依赖，带 Git 元数据以供 Makefile 写入 RTL 版本信息。

## 构建和验证界限

[工具版本](evidence/environment.txt) 包括 GCC 15.2、RISC-V Linux GCC 15.2、RISC-V ELF GCC 16.1、firtool 1.62.1、Yosys 0.67+102 和 Icarus 14.0。主机构建需 make、GCC、bison、flex、zlib 等依赖。先将非 wrapper 的 riscv64-unknown-linux-gnu 工具和 riscv64-unknown-elf 工具加入 PATH。避免在 Nix 编译器包装器环境中为 main.o 额外添加加固参数。AM 与 klib 历史使用 Nix wrapper，[build.sh](build.sh) 单独显式固定其参数，按 ARCH=riscv64-xs、-j1 重建。首次直接使用相同编译器导致 UART 和 printf 代码长度变化，RAM 少 128 B，拒绝接受。修复后 [9 份 RAM 镜像](evidence/rebuild.log) 均精确匹配。ELF 中的构建路径和调试信息可不同。

- build 包含软件、NEMU、独立参考检查。将 [nemu.config](patches/nemu.config) 用作 shanhai_defconfig，执行 `make -C "$NEMU_HOME" __NOT_DEFINED=1 -j1 shanhai_defconfig` 和 `make -C "$NEMU_HOME" __NOT_DEFINED=1 -j1`。该参数关闭教学仓自动 Git 提交，未跳过 CSR 比较。
- full 的硬件阶段使用 xs-env 的 nix develop，先运行 `mill -i xiangshan.runMain top.VdotCsaMain --config KunminghuV2Config`，随后在 XiangShan 分别以 sim-verilog 和 emu 为目标，使用 `CONFIG=KunminghuV2Config RELEASE=1 EMU_THREADS=2 EMU_TRACE=fst JVM_XMX=16G -j1`。JVM 上限可用 JVM_XMX 设置。先检查机器资源。full 包括新增定向回归、三轮交替、另三档及 6/16 步，耗时较长。每次独立进程，种子 0。结果与冻结计数不同会保留新 CSV 并报错。
- 已验证的双八模拟器源自第三轮增量展开，在原 SimTop FIR 中替换六个 DecodeUnit、两个 VIAluFix 和一个 CSR。第五轮已验证公开补丁应用与干净软件镜像。尚未从网络空目录完整重建 NEMU、香山或走完 full。可运行快照与这些待验路径分别记录。

## 实验结果与入口

[五条指令与覆盖矩阵](COVERAGE.md) · [完整结果表](evidence/results.csv) · [两步窗口](evidence/windows.csv) · [16 步校验](evidence/rtl16.log) · [Host、NEMU、整核解码](evidence/decode.log)

模型来自 [Karpathy TinyLlamas](https://huggingface.co/karpathy/tinyllamas/tree/main/stories260K)，原模型和 tok512 校验值见 [model.sha256](reference/model.sha256)。使用既有 Dense INT8 权重、INT32 点积、FP32 反量化和非线性。输入为 BOS 1，下一步读取真实 Argmax。计时覆盖每位置完整前向到 Argmax，两窗口求和，校验在计时外。每档同一 ELF，仅变更选择器与权重物理排布。冷启动不预热，不恢复快照。三轮相同种子结果一致。

| 内核 | 轮数 | cycles | minstret | 同条件 RVV 比 |
|---|---:|---:|---:|---:|
| rv2 | 3 | 375182 | 158795 | 1.000000× |
| old | 1 | 269957 | 311979 | 1.389784× |
| swg | 1 | 249221 | 229739 | 1.505419× |
| u16 | 1 | 169295 | 112519 | 2.216143× |
| zero | 3 | 166330 | 84750 | 2.255648× |

三轮档的最小值、中位数、最大值相同。[八乘独立交叉记录](evidence/perf/fixed-swg.log) 支持备选。第三轮 [553235 / 222257](evidence/full.csv) 使用不同公共软件。插桩图只描述原 u16 与 rv16 的提交归因。16 步校验镜像的输出为 “Once upon a time, there was a little girl named Lily. She”，该长度不能说明长上下文性能。

## PPA 与物理复现

```bash
# 开发树缺少 PDK 时先在新目录取平台文件。独立副本自带 PDK 时可跳过。
bash "$pkg/pdk.sh" "$out/nangate45"
export PDK="$out/nangate45"
bash "$pkg/run.sh" map "$out/mapping"
bash "$pkg/run.sh" physical "$out/physical"
```

map 使用 Yosys read_slang、ABC、OpenSTA 2.7.0、iverilog/vvp。physical 直接读取已归档网表，OpenROAD 26Q3 单线程，Nangate45 typical，10 ns，0 输入输出延时，0.05 ns 输入跃变，5 fF 输出负载，38% 初始利用率，0.62 放置密度，hold 修复目标 0.05 ns。仅运行至全局布线。工具经 PATH 或 STA_BIN、OPENROAD 指定。平台文件来自 [OpenROAD-flow-scripts](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/master/flow/platforms/nangate45)，下载后按 [六项哈希](pdk.sha) 拒绝漂移。

[七档同条件综合](data/mapped.csv) · [单元表](data/hist.csv) · [增量](data/delta.csv) · [等任务能耗](data/power.csv) · [独立算术 DSE](data/dse.csv) · [历史平衡树超时](evidence/dense-stop.txt)

Dense 行使用已完成同条件映射的 CSA 版本。修复版到双八从 53507.230 增至 58136.428 µm²，增加 8.65%。新增 32 个 DFF 占 144.704 µm²，组合逻辑净增 4484.494 µm²。高半权重门控后进入八个新增乘法器与归约网络，低路共享原乘法器，高路复用稀疏末级累加器。映射后 XOR 与 XNOR 净增 1727.138 µm²，MUX 净增 71.820 µm²，不能将重映射后的每个单元唯一归到某个 RTL 算子。全模块布局前最差 setup 裕量为 6.2418 与 6.3964 ns，点积端点为 7.1344 与 7.1049 ns。

[真实 W1 顺逆序](evidence/pick.log) 以 172×64 有效 MAC 计，swg 的 3259/3361 周期与 u16 的 1558/1462 周期分别对应均值 3.326 和 7.290 有效 MAC/周期。两者在双八 DUT 上，未直接测量八乘硬件面积效率。[常驻内核独立窗口](evidence/resident.csv) 的 W1 为 1440/1396 周期。使用真实八乘 swg、双八 zero 的两步吞吐除以单实例模块面积得到 1.379× 代理比。该比值含软件差异，不代表整核面积效率。

[门级任务](evidence/power128.log) 采用 100 MHz、4 预热、128 测量、零延时 VCD。稠密双行更新平均总功率 5.049 → 7.905 mW，任务周期减半，能耗 100.975 → 79.052 pJ，降低 21.71%。稀疏任务能耗 57.621 → 59.375 pJ，增加 3.04%。均为单模块布局前估算，未计整核、毛刺、布线和时钟树。

[第五轮早期检查点](data/checkpoints.csv) · [八乘放置](data/10-fixed-placed.svg) · [第二轮八乘布局截图](plots/10-r2-fixed-global.png) · [第二轮八乘最差路径](plots/10-r2-fixed-path.svg)

第二轮重载 global.odb 得到 49626 个单元、59112.116 µm²、42.163% 利用率。其 [setup/hold](evidence/legacy/timing-global.log) 为 5.6535/0.0350 ns。该记录与第五轮后续物理实验分开保存。没有详细布线、SPEF、物理签核或实芯片频率结论。

## 图表索引

[01 指令](plots/01-isa.svg) · [02 数据通路](plots/02-datapath.svg) · [03 布局](plots/03-layout.svg) · [04 调度](plots/04-schedule.svg) · [05 性能](plots/05-performance.png) · [06 原版归因](plots/06-profile-r3.png) · [07 DSE](plots/07-dse.svg) · [08 面积代理](plots/08-area.svg) · [09 门级能耗](plots/09-energy.svg) · [10 物理检查点](data/10-fixed-placed.svg) · [11 覆盖](plots/11-coverage.svg) · [12 自主反馈](plots/12-feedback.svg)

原始日志保留实验时路径用于追溯，运行入口不从这些路径读取文件。请将新结果写到独立目录，保留现有日志和哈希清单。
