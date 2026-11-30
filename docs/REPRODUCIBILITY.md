# Reproduction guide / 复现指南

## What is preserved / 已保留资料

The five files explicitly supplied for this project are copied byte-for-byte. Their SHA-256 hashes are in `provenance/source_manifest.json`. Eighteen figure images are extracted from the PDF and recorded in `provenance/figure_manifest.json`. Figures 1–17 preserve the embedded raster images. Figure 18 combines vector curves with an embedded legend, so its complete region is rendered from page 12; the scale and crop coordinates are recorded.

本项目原样保存指定的 5 个文件，校验值在 `provenance/source_manifest.json`。18 张图从 PDF 中提取，图号、页码、尺寸和校验值在 `provenance/figure_manifest.json`。图 1–17 保留嵌入位图；图 18 是矢量曲线与位图图例的组合，因此完整渲染第 12 页的图区域，并记录倍率和裁切坐标。

## Rerun new examples / 重跑新示例

From the repository root / 在项目根目录执行：

```bash
python scripts/generate_data.py --steps 4 --samples 200 --output results/runs/data_d4
python scripts/run_training.py --config configs/two_qubit_d4.json --output results/runs/train_d4
python scripts/run_training.py --config configs/two_qubit_d15.json --output results/runs/train_d15
python scripts/run_noise.py --training-run results/runs/train_d15 --x 0.3 --output results/runs/noise_2q
python scripts/run_noise.py --preset configs/three_qubit_d1.json --x -0.3 --output results/runs/noise_3q_d1
python scripts/run_noise.py --preset configs/three_qubit_d5.json --x -0.3 --output results/runs/noise_3q_d5
```

The reference results include these six tasks: one data export, two training runs, and three noise comparisons. Each noise comparison contains the target/learned circuits under ideal evolution and four channels. Software versions, inputs and settings are saved. Floating-point optimization paths and runtimes may vary by platform; the fixed seeds do not guarantee bitwise identical optimizer outputs on every system.

参考结果包含上述 6 项任务：1 次数据导出、2 次训练、3 组噪声比较。每组噪声比较含原始/学习两条线路、无噪声条件和 4 种噪声。软件版本、输入和配置均已保存。不同平台上的浮点优化路径与耗时可能不同，固定种子不意味着所有环境逐位一致。

## Mapping to the supplied work / 与原资料的关系

| Material / 资料 | Role / 用途 | Packaged status / 整理状态 |
|---|---|---|
| `d.ipynb` | Two-qubit data, d=4 / 两比特数据生成 | Portable CSV generation; bit-order conversion tested / 可移植生成，已验证编号转换 |
| `QCL-improved.ipynb` | Even-qubit analytic-gradient engine; default n=2 / 偶数比特解析梯度引擎，默认 2 比特 | Core retained; complete two-qubit workflow / 保留核心，完成两比特流程 |
| `3qubit-Ising .ipynb` | Learned D=2 circuits with stored angles / 存储角度的 D=2 学习线路 | Four presets split and circuits checked / 拆出四组配置并检查线路 |
| `3qubit-Heisenberg.ipynb` | Original three-qubit evolution / 三比特原始演化 | Gate sequence checked; new noise interface / 核对门序，增加噪声入口 |
| Paper Figs. 1–3 / 论文图 1–3 | Learning results / 学习结果 | Extracted, not exact regenerated figures / 已提取，非逐图重算 |
| Paper Figs. 4–11 / 论文图 4–11 | Two-qubit noise comparisons / 两比特噪声 | New protocol demos, not shot-for-shot reproduction / 新协议示例，不是逐次测量复现 |
| Paper Figs. 12–17 / 论文图 12–17 | Three-qubit noise comparisons / 三比特噪声 | Stored parameters tested at selected x / 已验证选定输入的已有参数 |
| Paper Fig. 18 / 论文图 18 | Repeated use for longer evolution / 更长时间复用 | Extracted only; this experiment was not rerun / 仅提取，未重跑该实验 |

## Differences from the paper / 与论文设置的区别

- The paper describes Nelder–Mead; the supplied improved notebook and this package use L-BFGS-B with analytic gradients. / 论文描述 Nelder–Mead，改进 Notebook 与新项目使用解析梯度 L-BFGS-B。
- The new defaults use three starts; historical defaults use fifteen. / 新示例使用 3 个初值，原改进 Notebook 默认 15 个。
- Bit order is made consistent explicitly. The default diagonal entangler is projected onto unit-modulus phases; legacy rounded values remain selectable. / 显式统一比特顺序，默认纠缠算符使用单位模相位，可选旧舍入值。
- The density-matrix comparison excludes measurement/readout/shot effects and makes the transpiled gate basis explicit. / 密度矩阵比较不包含测量、读出和采样效应，明确指定编译门基。
- No guarantee of global optimality or universal noise improvement is made. Inspect both scaled observables and unscaled state fidelity. / 不保证全局最优或所有指标都改善，应同时检查缩放输出和未缩放态保真度。

## Scope limits / 范围限制

The generic core supports even qubit counts, and tests include input bases through eight qubits and independent two/four-qubit simulator checks. The selected sources do not provide a fully specified 4/6/8-qubit physical dataset and observable configuration, so this release does not claim those research experiments. There is no supplied three-qubit training routine in the selected four notebooks; three-qubit examples use the stored parameters.

通用核心支持偶数比特，测试覆盖到 8 比特的输入基，以及独立的 2/4 比特模拟对照。但本次指定资料没有完整的 4/6/8 比特物理数据和可观测量配置，因此项目没有声称完成这些研究实验。选定的四个 Notebook 也没有三比特训练程序，所以三比特示例使用已保存参数。

Historical full optimization, all 3,000,000-shot measurements, every x/d scan, and all 18 paper figures have not been rerun. The repository preserves this distinction in the figure gallery, documentation and result directories.

旧版完整优化、所有 300 万次采样、全部 x/d 扫描和论文 18 张图尚未逐项重跑。图集、文档和结果目录中均明确区分原始资料与新运行结果。

