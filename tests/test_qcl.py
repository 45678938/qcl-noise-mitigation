import ast,hashlib,json,math
from pathlib import Path
import numpy as np
import pytest
from scipy.linalg import expm
from qcl.core import FastQCL,input_basis,input_coefficients,check_gradient,default_targets,pauli_action
from qcl.data import two_qubit_step,two_qubit_data,entangler,SWAP
from qcl.training import TrainConfig

ROOT=Path(__file__).resolve().parents[1]


def notebook(name):
    return json.loads((ROOT/'notebooks/original'/name).read_text(encoding='utf-8'))


def d_reference():
    source=''.join(notebook('d.ipynb')['cells'][0]['source'])
    # Stop before the data-generation loop and all filesystem writes.
    code=source.split('x_vals =')[0]
    ns={}; exec(compile(code,'d_reference','exec'),ns)
    return ns


@pytest.mark.parametrize('steps',[0,1,4,15])
def test_generator_matches_original_after_bit_conversion(steps):
    old=d_reference()
    xs=np.array([-.9,-.3,0,.2,.9])
    targets,states,initial=two_qubit_data(xs,steps)
    for i,x in enumerate(xs):
        psi=old['initial2p'](x)
        evolved=np.linalg.matrix_power(old['U'],steps)@psi
        np.testing.assert_allclose(initial[i],SWAP@psi,atol=1e-13)
        np.testing.assert_allclose(states[i],SWAP@evolved,atol=1e-13)
        assert targets[i,0]==pytest.approx(old['expectation'](evolved,old['pauli'](1,2,3)))
        assert targets[i,4]==pytest.approx(old['expectation'](psi,old['q12']))


@pytest.mark.parametrize('n',[2,4,6,8])
def test_exact_input_basis(n):
    basis,_=input_basis(n)
    np.testing.assert_allclose(basis@basis.T,np.eye(len(basis)),atol=1e-13)
    states=input_coefficients([-.9,0,.8],n)@basis
    np.testing.assert_allclose(np.sum(abs(states)**2,axis=1),1,atol=1e-13)


@pytest.mark.parametrize('dense',[False,True])
def test_analytic_gradient(dense):
    xs=np.linspace(-1,1,11); targets,*_=two_qubit_data(xs,4)
    ev=entangler()
    if dense:
        rng=np.random.default_rng(9); h=rng.normal(size=(4,4)); ev=expm(-.2j*(h+h.T))
    model=FastQCL(2,2,ev,xs,targets)
    params=np.r_[np.random.default_rng(4).normal(size=12),1.1]
    assert check_gradient(model,params,checks=12)<2e-6
    assert model.value_grad(params)[0]==pytest.approx(model.loss(params),abs=1e-12)


@pytest.mark.parametrize('n',[2,4])
def test_qulacs_independent_reference(n):
    qulacs=pytest.importorskip('qulacs')
    from qulacs.gate import DenseMatrix
    xs=np.array([-.7,.15,.8]); rng=np.random.default_rng(7)
    diagonal=np.exp(1j*rng.normal(size=2**n))
    terms=default_targets(n)
    model=FastQCL(n,2,diagonal,xs,np.zeros((len(xs),5)),target_terms=terms)
    theta=rng.normal(size=model.parameter_count)
    circuit=qulacs.QuantumCircuit(n)
    k=0
    for _ in range(2):
        circuit.add_gate(DenseMatrix(list(range(n)),np.diag(diagonal)))
        for q in range(n):
            circuit.add_RX_gate(q,theta[k]);circuit.add_RZ_gate(q,theta[k+1]);circuit.add_RX_gate(q,theta[k+2]);k+=3
    reference=[]
    for x in xs:
        state=qulacs.QuantumState(n); state.set_zero_state(); enc=qulacs.QuantumCircuit(n)
        for q in range(n):
            enc.add_RY_gate(q,-np.arcsin(x))
            if q%2==0: enc.add_RZ_gate(q,-np.arccos(x*x))
            else: enc.add_RX_gate(q,-np.arccos(x*x))
        enc.update_quantum_state(state);circuit.update_quantum_state(state)
        reference.append(state.get_vector())
    np.testing.assert_allclose(model.statevectors(xs,theta),reference,atol=3e-12)


def test_normalized_entangler_and_conservation():
    u=two_qubit_step()
    np.testing.assert_allclose(u.conj().T@u,np.eye(4),atol=1e-13)
    assert np.max(abs(abs(entangler())-1))<1e-14
    for terms in default_targets(2)[1:]:
        op=pauli_action(2,terms)(np.eye(4,dtype=complex)).T
        np.testing.assert_allclose(u.conj().T@op@u,op,atol=1e-12)


def test_two_qubit_qiskit_export():
    pytest.importorskip('qiskit')
    from qiskit.quantum_info import Statevector
    from qcl.circuits import heisenberg,learned_two
    xs=np.array([-.3,.1,.8]); targets,true,_=two_qubit_data(xs,4)
    model=FastQCL(2,3,entangler(),xs,targets)
    theta=np.random.default_rng(5).normal(size=18)
    output=model.statevectors(xs,theta)
    for i,x in enumerate(xs):
        v=Statevector.from_instruction(heisenberg(2,x,4)).data
        assert abs(np.vdot(v,true[i]))**2==pytest.approx(1,abs=1e-12)
        v=Statevector.from_instruction(learned_two(x,theta,entangler())).data
        assert abs(np.vdot(v,output[i]))**2==pytest.approx(1,abs=1e-12)


@pytest.mark.parametrize('d',[1,2,3,5])
def test_three_qubit_presets_match_original_circuit(d):
    qiskit=pytest.importorskip('qiskit')
    from qiskit.quantum_info import Statevector
    from qiskit.qasm2 import dumps
    from qcl.circuits import learned_three
    preset=json.loads((ROOT/f'configs/three_qubit_d{d}.json').read_text())
    ns={'theta_opt':preset['theta'],'QuantumCircuit':qiskit.QuantumCircuit,'math':math,'dumps':dumps,
        'noise_bit_flip':None,'noise_depolarizing':None,'noise_damping':None,'noise_phase_damping':None}
    exec(compile(''.join(notebook('3qubit-Ising .ipynb')['cells'][14]['source']),'original_circuit','exec'),ns)
    old=Statevector.from_instruction(ns['cising']).data
    new=Statevector.from_instruction(learned_three(-.3,preset)).data
    assert abs(np.vdot(old,new))**2==pytest.approx(1,abs=1e-12)


def test_three_qubit_target_matches_original():
    qiskit=pytest.importorskip('qiskit')
    from qiskit.quantum_info import Statevector
    from qiskit.qasm2 import dumps
    from qcl.circuits import heisenberg
    ns={'QuantumCircuit':qiskit.QuantumCircuit,'math':math,'dumps':dumps,
        'noise_bit_flip':None,'noise_depolarizing':None,'noise_damping':None,'noise_phase_damping':None,'print':lambda *a:None}
    exec(compile(''.join(notebook('3qubit-Heisenberg.ipynb')['cells'][6]['source']),'original_target','exec'),ns)
    old=Statevector.from_instruction(ns['circ']).data
    new=Statevector.from_instruction(heisenberg(3,.3,1)).data
    assert abs(np.vdot(old,new))**2==pytest.approx(1,abs=1e-12)


@pytest.mark.parametrize('channel',['bit_flip','depolarizing','amplitude_damping','phase_damping'])
def test_noise_density_and_zero_noise(channel):
    pytest.importorskip('qiskit_aer')
    from qcl.circuits import heisenberg
    from qcl.noise import density_matrix
    circuit=heisenberg(3,.3,2)
    reference=density_matrix(circuit)
    np.testing.assert_allclose(density_matrix(circuit,channel,0.),reference,atol=3e-12)
    rho=density_matrix(circuit,channel,.01)
    assert np.trace(rho).real==pytest.approx(1,abs=1e-12)
    np.testing.assert_allclose(rho,rho.conj().T,atol=1e-12)
    assert np.linalg.eigvalsh(rho).min()>-1e-12
    assert np.linalg.norm(rho-reference)>1e-4


@pytest.mark.parametrize('kwargs',[{'depth':0},{'steps':-1},{'samples':1},{'seed':-1},{'delta':float('nan')},{'entangler_policy':'bad'}])
def test_invalid_configuration(kwargs):
    with pytest.raises(ValueError): TrainConfig(**kwargs).validate()


def test_original_checksums():
    for row in json.loads((ROOT/'provenance/source_manifest.json').read_text()):
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
