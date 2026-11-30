# 量子线路学习与噪声缓解（QCL）

**研究代码、论文结果图，以及可运行的两比特和三比特实验。**

[English](README.md) · [论文](https://arxiv.org/abs/2604.27648v3) · [论文图集](docs/FIGURE_GALLERY.md) · [复现指南](docs/REPRODUCIBILITY.md)

配套论文：**Effective Noise Mitigation via Quantum Circuit Learning in Quantum Simulation of Integrable Spin Chains**。作者：Wenlong Zhao、Yimeng Zhang、Yan Guo、Yufan Cui、Zhuohang Wang、Rui-Dong Zhu。按 arXiv:2604.27648（2026）预印本引用，所提供 PDF 为 v3，共 12 页、18 张图。

本项目利用守恒量和少量动力学信息训练较浅的量子线路，并比较原始演化线路与学习线路受到噪声后的表现。

![论文图 1：学习结果](figures/paper/figure_01.png)

*上图提取自论文；论文原图与本次新运行的结果分别保存。*

## 包含哪些内容

- 原样保留 4 个研究 Notebook 和论文 PDF。
- 从 PDF 中提取全部 **18 张结果图**，注明图号、页码和来源。
- 两比特数据生成程序，可导出原来的 10 个 CSV 文件。
- 使用解析伴随梯度的 QCL 训练程序，可固定种子并验证独立输入点。
- 将三比特 d=1、2、3、5 的已有参数拆分为 4 份配置。
- 比特翻转、去极化、振幅阻尼、相位阻尼四种噪声的比较工具。
- 中英文说明、两份教程 Notebook、测试和文件校验记录。

## 安装

在项目根目录打开终端，使用 Python 3.11 或更新版本：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

如果 PowerShell 不允许激活，可以用 `.\.venv\Scripts\python.exe` 替代后续命令中的 `python`。已有 Anaconda 科学计算环境也可以直接安装依赖。

需要可编辑安装、Jupyter 和完整测试时：

```powershell
python -m pip install -e ".[noise,notebooks,dev,reference]"
```

训练本身使用 NumPy/SciPy；Qiskit/Aer 用于噪声实验，Qulacs 用于独立对照测试。不需要显卡。已验证版本见 [requirements-tested.txt](requirements-tested.txt)。

## 第一次运行：两比特训练

```powershell
python scripts/run_training.py --config configs/two_qubit_d4.json --output results/runs/my_first_training
```

程序会自动生成训练目标，不再依赖原来的 `D:/desktop/qclcsv`。原 `d.ipynb` 实际设置的是 **演化 4 次**，虽然部分文件名含 `215`；新程序在配置和输出中明确记录 d。

如需运行论文中常用的 d=15、学习深度 D=3 设置：

```powershell
python scripts/run_training.py --config configs/two_qubit_d15.json --output results/runs/d15_training
```

每次使用新的结果目录，已有结果不会被覆盖。

| 输出 | 内容 |
|---|---|
| `summary.json` | 参数、软件版本、损失、缩放系数、梯度检查和优化状态 |
| `model.npz` | 优化角度、训练/测试数据、预测、量子态及保真度 |
| `train_predictions.csv` / `test_predictions.csv` | 训练/测试输入与五个可观测量的目标和预测 |
| `training.png` | 预测曲线及归一化量子态保真度 |

训练目标是 `[Z0, Ztot, Xtot, Ytot, Q]`，权重为 `[10,2,2,2,4]`，其中 `Q=XX+YY+ZZ`。经典缩放系数 a 只乘在预测的期望值上，不乘在量子态保真度上。

## 噪声比较

用刚训练的两比特模型：

```powershell
python scripts/run_noise.py --training-run results/runs/d15_training --x 0.3 --output results/runs/noise_2q
```

用原 Notebook 中保存的三比特参数，不需要重新训练：

```powershell
python scripts/run_noise.py --preset configs/three_qubit_d5.json --x -0.3 --output results/runs/noise_3q_d5
python scripts/run_noise.py --preset configs/three_qubit_d1.json --x -0.3 --output results/runs/noise_3q_d1
```

程序输出 `observables.csv`、密度矩阵、门数量、QASM 线路和噪声对比图。CSV 同时保留原始期望值、缩放后输出和两者的误差。

**新入口使用确定性的密度矩阵模拟，在明确的 `u/cx` 门集合上施加噪声。它不等同于旧 Notebook 的 300 万次采样，也不包含测量基变换噪声、读出误差和采样涨落。** 因此不能把新曲线称为论文原图的逐点复现。

已有三比特参数在某些缩放后的可观测量上表现较好，但不一定准确拟合完整量子态。项目保留所有指标，不只展示改善的情况。

## 单独生成原格式 CSV

```powershell
python scripts/generate_data.py --steps 4 --samples 200 --output results/runs/data_d4
```

这会生成 10 个兼容旧 Notebook 命名的 CSV、输入网格、态数据和元数据。文件名中的 `215` 只是兼容旧文件；实际步数以 `metadata.json` 为准。

## 修改配置

复制 `configs/two_qubit_d4.json` 后修改：

| 参数 | 意义 |
|---|---|
| `steps` | 原始目标线路演化次数 d |
| `delta` | 原始演化参数 δ |
| `depth` | 学习线路深度 D |
| `samples` / `test_samples` | 训练和测试输入点数 |
| `restarts` | 不同初始角度的优化次数 |
| `maxiter` / `maxfun` | 迭代上限 / 函数求值上限 |
| `seed` | 随机种子 |
| `entangler_policy` | `unitary_phase` 使用严格单位模；`legacy_rounded` 保留旧文件舍入值 |

默认使用 `unitary_phase`，以便可靠导出到 Qiskit。`legacy_rounded` 只用于数值对照，噪声导出入口会拒绝它。

## 已执行的示例

| 两比特设置 | 训练损失 | 测试点平均态保真度 | a |
|---|---:|---:|---:|
| d=4、D=3 | 0.03239947 | 0.98604011 | 0.981677 |
| d=15、D=3 | 0.02898606 | 0.95666895 | 1.036494 |

本次 d=15 两比特示例在所用编译规则下，原始/学习线路的 CNOT 数分别是 60/6。三比特 d=1 参数示例则都是 12 个 CNOT，因此不能一概声称每种配置都缩短了线路。

完整结果在 `results/reference/`，验证记录见 [VALIDATION.md](docs/VALIDATION.md)。这些是本次新运行的实验，论文全部图尚未逐一重新计算。

## 教程与更多说明

```powershell
python -m pip install jupyterlab
python -m jupyterlab notebooks/01_quickstart_zh.ipynb
```

英文教程是 `notebooks/01_quickstart_en.ipynb`。

- [原始 Notebook 目录](docs/NOTEBOOK_CATALOG.md)
- [论文全部结果图](docs/FIGURE_GALLERY.md)
- [复现范围与方法](docs/REPRODUCIBILITY.md)
- [比特顺序、旋转符号及缩放约定](docs/NUMERICAL_NOTES.md)
- [GitHub 上传指南](docs/GITHUB_UPLOAD.md)

测试命令：`python -m pytest -q`；源文件校验：`python scripts/verify_sources.py`。本次完整环境中 30 项测试全部通过，无跳过项。

项目包含 [CITATION.cff](CITATION.cff) 和 [BibTeX](paper/references.bib)。目前是本地项目，尚未上传 GitHub，也没有替作者指定开源许可证。
