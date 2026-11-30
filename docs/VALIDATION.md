# Validation / 验证记录

2026-11-30 · Windows · Python 3.13.9 · CPU

- **30 tests passed, no skips. / 30 项测试通过，无跳过项。**
- All 6 notebooks passed schema and Python syntax checks. / 6 个 Notebook 通过格式与语法检查。
- Both bilingual tutorials were executed cell by cell using Python, capturing text and plots. The Jupyter kernel and browser interface were not tested. / 中英文教程均按顺序执行并保存文字与图形输出；未验证外部 Jupyter 内核及浏览器界面。
- SHA-256 checks verified 5 original files and 18 extracted figures. / 已校验 5 个原始文件与 18 张提取图。
- Saved training predictions, losses, states, fidelities, and CSV exports were recomputed and checked. Default train/test input sets are disjoint. / 已从保存参数重新计算预测、损失、态、保真度，并核对 CSV；默认训练与测试输入无重合。
- All 30 saved noise density matrices passed trace, Hermiticity and positivity checks. Observable errors and state fidelities were independently recalculated from the matrices. / 30 个噪声实验密度矩阵通过迹、厄米性与半正定检查，并重新核算可观测量误差和态保真度。
- Ten original-format data CSV files were checked against regenerated data. / 已核对 10 个原格式数据 CSV。
- Editable installation passed using existing scientific dependencies; a fresh network installation was not tested. / 使用现有科学计算依赖的可编辑安装通过；未测试从网络全新安装所有依赖。
- All local Markdown links resolve. Citation and workflow YAML parse successfully. / 本地 Markdown 链接均有效，引用与工作流 YAML 解析通过。

## Training runs / 训练结果

| Run / 实验 | Weighted loss / 加权损失 | Mean test state fidelity / 测试平均态保真度 | a |
|---|---:|---:|---:|
| [two_qubit_d15](../results/reference/two_qubit_d15/summary.json) | 0.02898606 | 0.95666895 | 1.036494 |
| [two_qubit_d4](../results/reference/two_qubit_d4/summary.json) | 0.03239947 | 0.98604011 | 0.981677 |

## Noise runs / 噪声实验

| Run / 实验 | Ideal learned-state fidelity / 无噪声学习态保真度 |
|---|---:|
| [noise_three_qubit_d1](../results/reference/noise_three_qubit_d1/summary.json) | 0.69667053 |
| [noise_three_qubit_d5](../results/reference/noise_three_qubit_d5/summary.json) | 0.41970960 |
| [noise_two_qubit_d15](../results/reference/noise_two_qubit_d15/summary.json) | 0.92962598 |

The archived three-qubit presets can fit some scaled observables while showing low state fidelity; see [numerical notes](NUMERICAL_NOTES.md). No universal noise improvement is claimed. / 三比特旧参数对部分缩放后可观测量拟合较好，但态保真度可能较低；详见数值说明，不应据此声称普遍改善。

Hosted GitHub Actions has not run and the project has not been published. The complete historical notebooks and all paper figures have not been rerun. / 尚未运行 GitHub 托管工作流，也未发布项目；未完整重跑历史 Notebook 或逐图复现论文。

Machine-readable record / 机器可读记录：[validation.json](../provenance/validation.json).
