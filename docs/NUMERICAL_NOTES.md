# Numerical conventions / 数值约定

## Source and implementation / 来源与实现

**English.** `src/qcl/core.py` is extracted from code cell 6 of `QCL-improved.ipynb`: the exact input-subspace representation, fused rotations, Pauli actions, analytic adjoint gradient, and multi-start optimizer are retained. Only an unreachable `return action` was removed. New modules package data generation, portable paths, circuit export, and result reporting. The four original notebooks are unchanged.

**中文。** `src/qcl/core.py` 提取自 `QCL-improved.ipynb` 的第 6 号单元（从 0 开始编号），保留输入子空间表示、旋转门、Pauli 作用、解析伴随梯度和多初值优化方法，只删除一行不会执行的 `return action`。新增模块负责数据生成、路径、线路导出和结果保存；4 个原始 Notebook 没有修改。

## Qubit ordering and input encoding / 比特顺序与输入编码

**English.** `d.ipynb` numbers site 1 as the most significant tensor factor. Qulacs/Qiskit and `FastQCL` number qubit 0 as the least significant bit. The package applies the two-qubit SWAP permutation to the original input states and evolution matrix. Therefore physical original site 1 is packaged qubit 0, and all ten generated CSV values retain their physical meaning. Tests compare this conversion directly against the original matrix expressions. On even qubits the code applies RY(asin x), then RZ(acos x²); on odd qubits it applies RY(asin x), then RX(acos x²). This follows the supplied code; the printed input-encoding expression in the manuscript is not silently substituted for it.

**中文。** `d.ipynb` 的第 1 个格点是张量积的最高有效位；Qulacs/Qiskit 和 `FastQCL` 的 qubit 0 是最低有效位。项目对原始两比特输入态和演化矩阵显式做 SWAP 重排，使原物理格点 1 对应新入口的 qubit 0，并保持 10 个 CSV 的物理意义。测试直接对照原矩阵表达式。偶数编号比特依次施加 RY(asin x)、RZ(acos x²)，奇数编号比特依次施加 RY(asin x)、RX(acos x²)。这里采用所提供代码的编码方式，没有用论文排版公式悄悄替换代码。

## Evolution order and rotation signs / 演化次序与旋转符号

**English.** Matrix products act right-to-left. The two-qubit Qiskit target therefore uses the reverse factor order of the NumPy product in `d.ipynb`. The three-qubit target uses the gate order in `3qubit-Heisenberg.ipynb`. Both are checked against independent original constructions. The variational rotations use the Qulacs convention exp(+iθP/2); Qiskit uses exp(−iθP/2), so exported angles are negated.

**中文。** 矩阵乘积从右向左作用，因此两比特 Qiskit 目标线路按 `d.ipynb` 矩阵因子的反序执行；三比特目标线路按 `3qubit-Heisenberg.ipynb` 中的门序执行。两者都与原构造做了独立核对。变分旋转沿用 Qulacs 的 exp(+iθP/2)，Qiskit 采用 exp(−iθP/2)，所以导出时对角度取负。

## Rounded entangler / 舍入后的纠缠算符

**English.** The original fixed diagonal is `[0.56011635−0.82841395i, 0.56011635+0.82841395i, 0.56011635+0.82841395i, 0.56011635−0.82841395i]`. Its printed values are only approximately unit modulus. `unitary_phase` keeps the phases and sets every modulus to one; this is the default and supports exact Qiskit circuit export. `legacy_rounded` preserves the original values without hidden state normalization. The core still permits the latter for numerical comparison, but the physical-circuit exporter rejects it.

**中文。** 原固定对角元为上述 8 位小数，模长只近似等于 1。默认 `unitary_phase` 保留相位、把模长设为 1，便于导出严格幺正的 Qiskit 线路；`legacy_rounded` 完整保留舍入值，不暗中归一化训练态。后者可用于数值对照，但噪声线路导出器会拒绝使用它。

## Loss, scale, and fidelity / 损失、缩放与保真度

**English.** The five training targets are Z0, Ztot, Xtot, Ytot, and Q=XX+YY+ZZ, with weights 10,2,2,2,4. Conserved targets are computed from the input state; Z0 is computed after the specified target evolution. The paper's Hamiltonian normalization must be distinguished from this code's Q normalization. Training fits `a × expectation`; a is a classical output scale, not a quantum operation. Raw/scaled errors and normalized state fidelity are stored separately. Scaled outputs may exceed the eigenvalue range of an observable and should not be interpreted as direct expectations of a normalized density matrix.

**中文。** 五个训练目标和权重分别为 Z0、Ztot、Xtot、Ytot、Q=XX+YY+ZZ 以及 10、2、2、2、4。守恒目标从输入态计算，Z0 从指定演化后的态计算。Q 的归一化需要与论文的 Hamiltonian 定义区分。训练拟合的是 `a × 期望值`；a 是经典输出缩放，不是量子操作。原始/缩放后误差、归一化量子态保真度分别保存。缩放后的输出可能超出可观测量的本征值范围，不能将其直接解释为归一化密度矩阵的期望值。

## Three-qubit presets and observed limitations / 三比特参数与观察到的限制

**English.** The Ising notebook contains successive parameter assignments labeled d=1,2,3,5, all with learned depth D=2. Running all cells selects the final d=5 set. However, the saved circuit drawing shows angles from d=1. This is why each set is now a separate JSON file with source cell indices. The scale values are approximately 1.4849, 1.0522, 1.6337, and 1.5545; they are retained rather than forced toward one. No three-qubit training pipeline or raw training dataset was among the selected files.

At x=−0.3, the new noiseless d=5 three-qubit evaluation gives normalized state fidelity about **0.41971**, despite much smaller errors for certain scaled observables. This is an observed distinction between fitting selected observables and reconstructing the full state, not a claim of full-state agreement. At d=1 both target and learned circuits have 12 CNOTs in the chosen basis. Results are saved without selecting only favorable cases.

**中文。** 三比特 Ising Notebook 连续给出了 d=1、2、3、5 的参数，学习深度均为 D=2；“运行全部”会选择最后的 d=5。然而保存的线路图显示的是 d=1 的角度。因此现在把每组参数拆成独立 JSON，并记录来源单元。对应缩放系数约为 1.4849、1.0522、1.6337、1.5545，均按原值保留。本次指定的文件中没有三比特训练流程及其原始训练数据。

本次在 x=−0.3 计算三比特 d=5 的无噪声学习态时，归一化态保真度约为 **0.41971**，尽管部分缩放后可观测量的误差较小。这说明“拟合若干可观测量”和“重建完整量子态”是不同的检验，不能混为一谈。d=1 时原始和学习线路在所选门基下都含 12 个 CNOT。所有结果均已保存，没有只挑改善的情况。

## Noise protocol / 噪声协议

**English.** Historical notebooks use finite-shot measurement circuits, manual parity formulas, and errors associated with `u1/u2/u3` and `cx`. Gate names after transpilation depend on compiler settings; the new protocol explicitly compiles to `u/cx` with optimization level zero and attaches errors to those gates. Bit flip uses p=0.005, other channels p=0.01. Bit-flip and damping two-qubit errors are tensor products of one-qubit errors; depolarizing noise uses a two-qubit channel. Input-preparation gates are included. Measurement rotations, reset/readout errors and shot fluctuations are excluded from the new density-matrix protocol, so it is not a numerical replica of the old measurement experiment.

**中文。** 原 Notebook 使用有限次测量、手工奇偶校验公式，以及绑定在 `u1/u2/u3`、`cx` 上的噪声。编译后的门名受编译设置影响；新协议明确使用 `u/cx`、优化等级 0，并把噪声绑定到对应门。比特翻转 p=0.005，其他通道 p=0.01；两比特翻转和阻尼为单比特通道的张量积，去极化为两比特通道。输入制备门包含在内。新密度矩阵协议不包含测量旋转、重置/读出误差或采样涨落，因此不能等同于原测量实验。

Reference API documentation / 接口参考：[AerSimulator](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html), [NoiseModel](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.noise.NoiseModel.html).

