# 山海核 · 2026-12-22 本地冻结索引

采用工作区根目录下的 **r5final.20261222/round5**。这里存放 277 个清单项目，约 320 MiB。其 archive.sha256 自身的 SHA-256 为 `2e9dab23e9e2c43300da6acfae55d15a43054b0ffee36fda7ba061c283a08171`。清单不包含自身。该目录是独立工作副本，不是官网提交压缩包。模型和运行库仅供本地使用，未对外发布。

| 项目 | 入口或证据 |
|---|---|
| 复现及精度口径 | [README](README.md)、[入口](run.sh)、[依赖锁](dependencies.json) |
| 补丁及输出 | [公开链](evidence/public.log)、[双八](public-pair.json)、[修复八乘](public-fixed.json) |
| 选定硬件 | VDOT2ACC.VV，保留其余四指令，双八 emu SHA-256 为 `5bb7ad60d1077b075c6e33d5743f404ebdcae80e623e110d0d23b7cfb11bc00b` |
| 选定软件 | zero 双八两步镜像 SHA-256 为 `d1e6767f6a08e586cbe1c716e8fa39faea00d365b5102aa5f725a44e9c789bf9`，八乘 swg 备选 |
| 性能 | [正式口径](evidence/results.csv)、[三轮交替](evidence/perf)、[自主反馈](evidence/feedback.csv) |
| 功能 | [22 项矩阵](COVERAGE.md)、[CSV](data/coverage.csv) |
| PPA | [综合](data/mapped.csv)、[等任务](data/power.csv)、[物理检查点](PHYSICAL.md) |
| 入口检查 | [静态检查](logs/entry-static-check.txt)、[最终加载器解析](logs/finalize.EoUiiOFv/log)、[冻结命令](logs/finalize.EoUiiOFv/command) |
| 状态 | 两份可执行文件和 NEMU 共享库均解析到副本内，未运行任何 guest。未重验旧归档、复跑性能、功能、综合或镜像构建。空目录联网构建和完整 full 路径未执行。 |

切勿将 r5freeze.20261222 当作最终目录。首次候选的加载器检测错误地固定了输出行数。保留 [首次日志](logs/freeze.6DDMqNG0/log)，最终副本只更换 run.sh 及其清单条目。相同载荷直接沿用首次生成的清单项，未再次遍历旧归档进行校验。原回退树 r5base.ev3Oz5J4/tree 保留不动。原物理队列已终止。
