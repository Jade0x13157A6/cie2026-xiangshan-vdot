# 选拔赛迭代版本：融合累加与 Transformer 推理

本目录保存已验证应用的实际源码、生成的量化数据头文件及参考数据；未归档构建产物。模型为 llama2.c 的 Stories260K（https://github.com/karpathy/llama2.c），原始模型与 tokenizer 的校验和见 `MODEL_SHA256SUMS`（如已归档）。第三方模型和工具沿用其原始许可；原始模型 checkpoint 不在此目录中。

## 复现

工作区要求与根目录 README 中的初赛说明相同，使用 `patches/final/*-base.txt` 固定的提交，在独立、干净的工作区运行：

```bash
bash cie2026-jade-vdot/scripts/apply-final-patches.sh "$PWD/xs-env"
```

此补丁是相对于原始基线的完整版本，不要先应用旧 `patches/s24`。将所需应用目录由 `cie2026-jade-vdot/software/final/apps/` 复制至 `xs-env/nexus-am/apps/`（不要覆盖已有的不同版本）。依照根目录的环境和构建说明生成新的 XiangShan emu 与 NEMU。进入 `xs-env` 的 `nix develop` 环境，确认 AM_HOME 等变量后，运行下列命令（从 workspace 执行）：

```bash
APP="$PWD/xs-env/nexus-am/apps/vdot-stories260k-rvvquant-final-2-r3"
make -C "$APP" ARCH=riscv64-xs -j2
"$PWD/xs-env/XiangShan/build/emu" --no-diff -C 150000000 \
  -i "$APP/build/vdot-stories260k-rvvquant-final-2-r3-riscv64-xs.bin"
```

预期完成标记：`STORIES RVVQUANT FINAL ALL PASS`、`HIT GOOD TRAP`。差分验证使用 `vdot-stories260k-rvvquant-e2e-2`，将 `--no-diff` 改为 `--diff="$PWD/xs-env/NEMU/build/riscv64-nemu-interpreter-so"` 并使用对应应用的 bin。两者计时范围不同。

`../../scripts/final/` 保留实验生成脚本；它们依赖原工作区结构、NumPy（模型相关）或 Yosys/ABC/OpenSTA、Nangate45 等工具（PPA 相关）。生成脚本可能创建/临时替换 RTL，应只在独立工作区使用。直接使用本目录的实际应用源码可以避免重新生成模型头文件。PPA 原始映射网表、VCD 和可执行文件未随仓库提交，需重新生成。详见 `../../docs/STAGE3_REPORT.md` 和 `../../results/stage4/` 的实验记录。

## 长上下文连续前向验证

应用 `vdot-stories260k-context-512` 保留实际运行的 512 容量配置、固定输入与 Host 参考数据。将该应用复制到 `xs-env/nexus-am/apps/` 后，在已构建最终版 emu 的 Nix 开发环境中，从 workspace 执行：

```bash
APP="$PWD/xs-env/nexus-am/apps/vdot-stories260k-context-512"
make -C "$APP" ARCH=riscv64-xs -j2
"$PWD/xs-env/XiangShan/build/emu" --no-diff -C 2000000000 \
  -i "$APP/build/vdot-stories260k-context-512-riscv64-xs.bin"
```

此命令运行原始 512 位置目标，耗时很长；仅查看归档结果无需重新运行。已归档的实际实验在 148 个 PASS 位置后停止，128 检查点的三项参考一致性指标均为 128/128。见 [原始记录](../../results/stage4/stories260k-context-512/summary.md)。生成脚本为 `../../scripts/final/stage4_stories_context512.py`；归档源码可直接编译，无需重新生成模型数据。
