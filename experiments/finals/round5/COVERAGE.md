# 五条指令的冻结证据

[原始覆盖表](data/coverage.csv) · [可缩放图](plots/11-coverage.svg) · [五条指令](plots/01-isa.svg)

P 表示对应整核场景通过。N 表示该项定向断言仅由独立 NEMU 直接支持。U 表示所列范围未执行或没有直接证据。X 表示该项不适用。同一程序支撑多行时只计一次，矩阵的格数不能当作程序数。旧四指令的 NEMU 全掩码结果单独保留。

| 检查 | VDOT | S24 | ACC | S24.ACC | 2ACC | 主要证据 |
|---|---|---|---|---|---|---|
| 有符号输入、别名、整寄存器结果 | P | P | P | P | P | [旧四条](evidence/compat/regs.py-128.log) 与 [双八](evidence/screen.scMMJ605-regs.log) |
| 有符号边界及模回绕定向断言 | X | X | N | N | N | [transition](evidence/transition-nemu.log) |
| 两路独立结果 | X | P | X | P | P | [交错依赖](evidence/compat/branch.py.log) 与双八别名 |
| 非法 SEW、LMUL 和零 VL 非法组合 | P | P | P | P | P | [regular](evidence/compat/trap.py-regular.log)、[corner](evidence/compat/trap.py-corner.log)、[双八 trap](evidence/screen.scMMJ605-trap.log) |
| 合法零 VL 保持旧 vd | N | X | X | X | X | [定向源码](src/transition.c) |
| 非法 VL 或 vstart 陷阱 | X | P | P | P | P | regular、双八 trap |
| 非法 vm、CSR、目的寄存器保护 | P | P | P | P | P | [vm](evidence/compat/trap.py-vm.log)、[陷阱检查代码](evidence/tests/trap.py) |
| 两套 ta/ma 与 tu/mu 策略混合链 | N | N | N | N | N | transition 比较整寄存器与链末结果 |
| 稀疏元数据非法 | X | P | X | P | X | [metadata](evidence/compat/trap.py-metadata.log) |
| 元数据 65,536 种逐编码检查 | X | N | X | N | X | [四指令 NEMU](evidence/masks65536.log) |
| RAW、背靠背、标准 RVV 交错 | P | P | P | P | P | [分支源码](evidence/tests/branch.py)、[发射窗口](evidence/screen.scMMJ605-issue.log)、[rv2](evidence/perf/alternate-01-rv2.log) |
| 分支切换 | P | P | P | P | N | branch 与 transition |
| 实际预测错误次数 | U | U | U | U | U | 无事件追踪 |
| 最终整核真实矩阵 | U | U | P | P | P | [W1](evidence/screen.scMMJ605-W1.log)、[W2](evidence/screen.scMMJ605-W2.log)、[顺逆序](evidence/pick.log) |
| 最终整核完整模型 | U | U | P | U | P | [swg](evidence/perf/pilot-01-swg.log)、[zero](evidence/perf/alternate-02-zero.log) |
| 16 步反馈和 KV | U | U | U | U | P | [整核](evidence/rtl16.log)、[独立 NEMU](evidence/nemu16.log)、[位置表](evidence/feedback.csv) |

Dense VDOT 在合法 e8,m1、vm=1 下，vstart ≥ vl 时保留旧目的，否则按固定八元素计算。其余四条要求 VL=8、vstart=0。正常写入清除未用高位。非法配置执行异常 2，检查 mcause、mepc、故障字 mtval、vl、vtype、vstart、vcsr 和最后的完整 vd。兼容回归含七个原程序，不能把其中的普通 Attention 测试计入五种操作的专用向量测试。

元数据穷举对两条稀疏操作合计 2,592 条合法和 128,480 条非法，合法掩码仍为 1,296 种。s24x2 在真实矩阵上用互补掩码恢复稠密结果，不代表稀疏模型部署。16 步使用单独的校验镜像，独立 NEMU 对 Host 的逐位置 logits 和有效 KV 前缀复核，整核 Difftest 验证运行与反馈。102 是新增 NEMU 程序动态执行的自定义指令数，属于一个程序。既有 SAT 日志只保留原证明范围，未证明整个最终整核。
