# 第一阶段：开发环境部署与 VADD 指令验证

**参赛队伍：山海核**　　**平台：XiangShan 昆明湖 V2（KunminghuV2Config）**

## 1.1 环境部署与 Hello XiangShan

本项目采用 `xs-env` 管理 XiangShan、NEMU、nexus-am 及相关子仓库，在 Nix 开发环境中构建 Verilator 仿真器和 RISC-V 测试程序。实际测试使用的 Nix 环境包括 Verilator 5.048、GCC 15.2.0、OpenJDK 21.0.12、Mill 0.12.17 和 Clang 21.1.8。完整工具版本见 [环境与 VADD 记录](STAGE1_ENVIRONMENT_AND_VADD.md)。

Hello XiangShan 程序在处理器仿真器中输出：

```text
The first instruction of core 0 has commited. Difftest enabled.
hello xiangshan, I am Ruijue Luo, IP address: 10.172.202.240
Core 0: HIT GOOD TRAP
```

IP 地址是 Hello 程序中的测试标识。仿真启用了 RTL–NEMU Difftest，并正常结束。运行日志：[hello-xiangshan.log](../results/stage1/hello-xiangshan.log)。程序源文件归档在 `source/nexus-am/apps/hello-jade/`。

![Hello XiangShan 仿真运行输出](../results/stage1/hello_xiangshan.png)

## 1.2 开发环境与操作记录

开发环境通过 `xs-env` 和 Nix 统一管理，构建 XiangShan Verilator 仿真器、NEMU 参考模型及 `nexus-am` 测试程序。测试程序在 RTL–NEMU Difftest 模式下运行；VADD 同时采集执行单元全波形，用于分析操作数、控制信号和计算结果。

开发环境配置见 [工具与系统记录](../results/environment.txt)，测试过程分别记录在 [Hello XiangShan](../results/stage1/hello-xiangshan.log) 和 [VADD](../results/vadd-wave-full.log) 日志中。基础环境与测试命令见 [环境与 VADD 记录](STAGE1_ENVIRONMENT_AND_VADD.md)。后续点积验证沿用相同的处理器配置与差分方法，按硬件版本分别保存模拟器和参考模型。

### 从基础环境到部署快照

部署采用 `KunminghuV2Config`、VLEN=128。主仓基准为 `c9ea86b`，实际环境由[依赖版本锁](../experiments/finals/round5/dependencies.json)、补丁和镜像共同确定。公开上游源树依次应用基础点积、四指令扩展和精确异常修复，得到八乘版本。再同步更新 Rocket Chip、YunSuan、XiangShan 和 NEMU，得到五指令双八版本。

| 核对对象 | 验证方法与证据 |
|---|---|
| 源码 | 从本地 Git 对象独立导出公开祖先版本，八乘与双八分别应用 11、15 份补丁，各核对 20 个相关文件，见[应用记录](../experiments/finals/round5/evidence/public.log) |
| 应用程序 | `ARCH=riscv64-xs` 下分别固定 AM 运行库与应用编译参数，9 份 RAM 镜像逐字节一致。带调试路径的 ELF 单独记录，见[重建日志](../experiments/finals/round5/evidence/rebuild.log) |
| 整核运行 | 双八模拟器在原 SimTop FIR 中增量替换 6 个 DecodeUnit、2 个 VIAluFix 和 1 个 CSR，搭配五指令 NEMU，保留 CSR 差分比较，见[冻结说明](../experiments/finals/round5/README.md) |

源码与镜像的复现范围分别限于补丁应用和软件构建。第三阶段的计时与自主生成使用已验证的增量整核快照，具体入口见 [README](../README.md#复现方法)。

## 1.3 VADD.VV 指令在香山中的执行过程

测试程序先设置 `SEW=e8`、`LMUL=m1`、`VL=8`，用两条 `vle8.v` 将两组 8-bit 数据送入 `v1` 和 `v2`，随后执行 `vadd.vv v3, v1, v2`，最后通过 `vse8.v` 将结果写回内存进行检查。指令编码为 `0x021101d7`，反汇编位置为 `0x80000168`。

```text
vsetivli / vle8.v    →   vadd.vv 译码   →   向量整数执行单元 VIAluFix
(SEW=e8, VL=8)          (vialuF)             输入有效、操作数和操作类型
                                                     ↓
内存中的 8 个结果  ←   vse8.v 写回      ←   执行结果与 vecWen 输出
```

波形中的执行单元路径：`TOP/SimTop/l_soc/core_with_l2/core/backend/inner_vfExuBlock/exus_2/VialuFix`。在已保存的波形中：

| 观察信号 | 观察值或行为 |
|---|---|
| `io_in_valid` | 有效输入到达执行单元 |
| `io_in_bits_ctrl_fuOpType` | `0x040` |
| `io_in_bits_ctrl_vpu_vsew` | `0x00`（e8） |
| `io_in_bits_data_src_0` | 低 64 位 `0x0102030405060708` |
| `io_in_bits_data_src_1` | 低 64 位 `0x0807060504030201` |
| `io_out_valid` | 随运算结果有效 |
| `io_out_bits_res_data` | 低 64 位 `0x0909090909090909` |
| `io_out_bits_ctrl_vecWen` | 随运算结果有效 |

输入分别代表 `[1,2,3,4,5,6,7,8]` 和 `[8,7,6,5,4,3,2,1]`，每个有效 Lane 的结果都应为 9。`vse8.v` 回读检查得到 `vadd.vv PASS: 8 lanes`，同时 Difftest 启用并以 `HIT GOOD TRAP` 正常结束。上述记录用于观察向量整数执行单元的输入、输出和控制信号。

![VADD 执行单元输入与输出](../results/waveforms/vadd_execution.png)

测试程序：[vadd_wave.c](../source/nexus-am/apps/vadd-wave-jade/vadd_wave.c)；运行日志：[功能验证](../results/vadd-wave-verification.log)与[全波形模式](../results/vadd-wave-full.log)。

从 VADD 波形可确定两个向量源进入执行单元及结果写回的位置。第二阶段沿用这些观察点，将逐字节相加扩展到跨元素归约。融合累加还需读取旧目的寄存器，因此另以连续依赖、源目的重叠和异常时目的寄存器保持测试验证写回行为，见[指令设计与验证](STAGE2_REPORT.md#26-融合累加微架构与工程集成)。
