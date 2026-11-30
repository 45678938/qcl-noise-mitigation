# Quantum Circuit Learning for Noise Mitigation

**Research code, paper figures, and reproducible two- and three-qubit experiments.**

[中文说明](README.zh-CN.md) · [Paper](https://arxiv.org/abs/2604.27648v3) · [Figure gallery](docs/FIGURE_GALLERY.md) · [Reproduction guide](docs/REPRODUCIBILITY.md)

Companion project for **Effective Noise Mitigation via Quantum Circuit Learning in Quantum Simulation of Integrable Spin Chains**, Wenlong Zhao, Yimeng Zhang, Yan Guo, Yufan Cui, Zhuohang Wang, and Rui-Dong Zhu, arXiv:2604.27648 (2026). The supplied PDF is version 3, with 12 pages and 18 figures; it is cited as a preprint.

The method trains a shallow circuit using conserved quantities and a dynamical observable. This repository packages the supplied research notebooks, the analytic-gradient training implementation, explicit three-qubit parameter sets, and small-system noise comparisons.

![Learning results from the supplied paper](figures/paper/figure_01.png)

*Figure 1 extracted from the supplied PDF. Paper figures are separate from the newly executed examples.*

## Included materials

- Four original notebooks, unchanged, including saved outputs where present.
- Original PDF and all **18 extracted paper figures**, indexed by figure number and page.
- Portable generation of the two-qubit training data and ten legacy CSV files.
- Two-qubit QCL training with analytic adjoint gradients, fixed seeds, and held-out evaluation.
- Four stored three-qubit parameter sets for target evolution counts d=1,2,3,5.
- Qiskit/Aer comparisons for bit flip, depolarizing, amplitude-damping, and phase-damping channels.
- English and Chinese tutorial notebooks, numerical notes, tests, and file checksums.

## Installation

Run from the repository root with Python 3.11 or newer:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Then:

```bash
python -m pip install -r requirements.txt
```

If activation is unavailable, use `.\.venv\Scripts\python.exe` instead of `python` on Windows. For an editable package plus notebooks and tests:

```bash
python -m pip install -e ".[noise,notebooks,dev,reference]"
```

Qulacs is optional and used for independent reference tests; the training core itself uses NumPy/SciPy. The validated environment is recorded in [requirements-tested.txt](requirements-tested.txt). No GPU is needed.

## First training run

```bash
python scripts/run_training.py --config configs/two_qubit_d4.json --output results/runs/my_first_training
```

The supplied `d.ipynb` uses **d=4**, despite filenames beginning with `data215`. This config preserves that evolution count. The training script generates its targets automatically and needs no machine-specific CSV directory.

For a d=15, D=3 example inspired by the paper setting:

```bash
python scripts/run_training.py --config configs/two_qubit_d15.json --output results/runs/d15_training
```

Each run saves:

| File | Contents |
|---|---|
| `summary.json` | Config, software versions, losses, scaling factor, gradient check, optimizer statuses |
| `model.npz` | Angles, entangler, input grids, targets, predictions, test states and fidelities |
| `train_predictions.csv` / `test_predictions.csv` | Five target observables and scaled predictions |
| `training.png` | Held-out predictions and normalized state fidelity |

The training loss uses `[Z0, Ztot, Xtot, Ytot, Q]` with weights `[10,2,2,2,4]`. `Q=XX+YY+ZZ` follows the code; it should not silently be relabeled as a differently normalized Hamiltonian. The classical scale `a` multiplies predictions, never the normalized quantum-state fidelity.

## Noise experiments

Use the model from the preceding training run:

```bash
python scripts/run_noise.py --training-run results/runs/d15_training --x 0.3 --output results/runs/noise_2q
```

Or use the preserved three-qubit parameters without retraining:

```bash
python scripts/run_noise.py --preset configs/three_qubit_d5.json --x -0.3 --output results/runs/noise_3q_d5
python scripts/run_noise.py --preset configs/three_qubit_d1.json --x -0.3 --output results/runs/noise_3q_d1
```

Outputs include `observables.csv`, density matrices, gate counts, QASM circuits, and `noise_comparison.png`. **The new benchmark uses exact density-matrix evolution with gate noise on an explicit `u/cx` basis. It does not reproduce the historical 3,000,000-shot measurement protocol, measurement-basis noise, or readout errors.**

Every comparison reports both raw and classically scaled observables, together with unscaled state fidelity. Improvements depend on the observable and setting. The supplied three-qubit parameters can fit selected scaled observables without accurately reproducing the entire state; see [numerical notes](docs/NUMERICAL_NOTES.md).

## Generate legacy CSV files

```bash
python scripts/generate_data.py --steps 4 --samples 200 --output results/runs/data_d4
```

The ten original CSV names are retained for compatibility; `metadata.json` records the actual evolution count. The two-qubit data and circuits use consistent **LSB qubit 0** labels, with an explicit SWAP conversion from the MSB indexing in `d.ipynb`.

## Verified snapshot

The included fixed-seed examples were newly executed during assembly:

| Two-qubit run | Training loss | Mean test state fidelity | Classical scale a |
|---|---:|---:|---:|
| d=4, D=3 | 0.03239947 | 0.98604011 | 0.981677 |
| d=15, D=3 | 0.02898606 | 0.95666895 | 1.036494 |

At x=0.3 for d=15, the compiled original/learned circuits have 60/6 CNOTs with the documented basis and no gate optimization. This is a gate-count comparison for that configuration, not a universal speedup. At d=1 in the three-qubit preset, both circuits contain 12 CNOTs.

See [validation](docs/VALIDATION.md) and [results/reference](results/reference) for all metrics, including unfavorable cases. These runs are not claimed to regenerate all paper figures or historical training trajectories.

## Tutorials and repository layout

```bash
python -m pip install jupyterlab
python -m jupyterlab notebooks/01_quickstart_en.ipynb
# Chinese tutorial:
python -m jupyterlab notebooks/01_quickstart_zh.ipynb
```

```text
src/qcl/               Training core, data, circuits, noise evaluation
scripts/               Training, CSV generation, noise, source verification
configs/               Two-qubit runs and four three-qubit parameter sets
notebooks/original/    Four unchanged research notebooks
notebooks/             English and Chinese executable introductions
paper/                 Supplied arXiv v3 PDF and BibTeX
figures/paper/         18 figures extracted from the PDF
results/reference/    Newly executed examples and machine-readable results
docs/                  Catalog, bilingual numerical/reproduction/upload guides
provenance/            Original-source and figure checksums, validation metadata
tests/                 Numerical, simulator, noise, and integrity checks
```

- [Original notebook catalog](docs/NOTEBOOK_CATALOG.md)
- [Reproduction guide / 复现指南](docs/REPRODUCIBILITY.md)
- [Numerical conventions / 数值约定](docs/NUMERICAL_NOTES.md)
- [Paper figure gallery / 论文图集](docs/FIGURE_GALLERY.md)
- [Upload guide / 上传指南](docs/GITHUB_UPLOAD.md)

## Tests and citation

```bash
python -m pytest -q
python scripts/verify_sources.py
```

Install the `reference` extra to run the independent Qulacs checks. The recorded validation ran all 30 tests without skips. The included GitHub Actions workflow has not been run remotely.

Use [CITATION.cff](CITATION.cff) or [BibTeX](paper/references.bib) to cite the accompanying preprint. No new software license has been assigned; see [license status](LICENSE_STATUS.md).

