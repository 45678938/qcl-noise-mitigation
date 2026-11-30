# Original notebook catalog / 原始 Notebook 目录

Files below are unchanged, including any historical outputs. / 下列文件均原样保留，包括历史输出。

| Notebook | Purpose / 用途 | Key settings and notes / 关键设置与备注 |
|---|---|---|
| [d.ipynb](../notebooks/original/d.ipynb) | Two-qubit target generator / 两比特目标数据 | d=4, δ=0.1, 200 inputs; writes to a fixed Windows directory / 写入固定 Windows 路径 |
| [QCL-improved.ipynb](../notebooks/original/QCL-improved.ipynb) | Analytic-gradient QCL / 解析梯度训练 | n=2, D=3, 15 starts, 2000 iterations, 30000 evaluations; external CSV path / 依赖外部 CSV 路径 |
| [3qubit-Ising .ipynb](../notebooks/original/3qubit-Ising%20.ipynb) | Learned three-qubit D=2 circuit / 三比特学习线路 | Four theta/a assignments; final assignment d=5; 3,000,000 shots / 四组参数连续赋值，最后为 d=5 |
| [3qubit-Heisenberg.ipynb](../notebooks/original/3qubit-Heisenberg.ipynb) | Three-qubit evolution / 三比特演化 | Default x=0.3, d=1, ideal simulation, 3,000,000 shots / 默认无噪声模拟 |

## Safer entry points for reuse / 推荐复用入口

Use `scripts/generate_data.py`, `scripts/run_training.py`, and `scripts/run_noise.py` for portable runs. They use explicit parameters, save results in a chosen directory and avoid overwriting existing output. / 推荐使用这三个脚本：参数明确、输出路径可选，且不会覆盖已有结果。

The two new tutorials, [English](../notebooks/01_quickstart_en.ipynb) and [中文](../notebooks/01_quickstart_zh.ipynb), use the packaged implementation. / 两份新教程使用整理后的程序。

## Preset provenance / 参数来源

Cell indices count from zero. / 单元编号从 0 开始。

| Target d | Theta cell | Scale cell | Scale a | Config |
|---:|---:|---:|---:|---|
| 1 | 5 | 6 | 1.4849338146506446 | [d1](../configs/three_qubit_d1.json) |
| 2 | 7 | 8 | 1.0521599822652936 | [d2](../configs/three_qubit_d2.json) |
| 3 | 9 | 10 | 1.6336509785270412 | [d3](../configs/three_qubit_d3.json) |
| 5 | 11 | 12 | 1.554508713771265 | [d5](../configs/three_qubit_d5.json) |

All four parameter sets reproduce their corresponding original circuit definition in statevector tests. This checks packaging accuracy, not the quality or provenance of the original training. / 四组参数均通过与原线路定义的态矢量一致性检查；这验证的是整理准确性，不等于验证原训练质量或完整训练来源。

