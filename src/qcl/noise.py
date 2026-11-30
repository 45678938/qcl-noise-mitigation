"""Deterministic gate-noise benchmarks; no shot/readout sampling is implied."""
import numpy as np
from qiskit import transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel,pauli_error,depolarizing_error,amplitude_damping_error,phase_damping_error
from .core import default_targets,pauli_action

CHANNELS=('bit_flip','depolarizing','amplitude_damping','phase_damping')


def noise_model(channel,p):
    if channel not in CHANNELS or not np.isfinite(p) or not 0<=p<=1:
        raise ValueError('Unknown channel or probability outside [0,1].')
    if channel=='bit_flip':
        one=pauli_error([('X',p),('I',1-p)]); two=one.tensor(one)
    elif channel=='depolarizing':
        one=depolarizing_error(p,1); two=depolarizing_error(p,2)
    elif channel=='amplitude_damping':
        one=amplitude_damping_error(p); two=one.tensor(one)
    else:
        one=phase_damping_error(p); two=one.tensor(one)
    model=NoiseModel(basis_gates=['u','cx'])
    model.add_all_qubit_quantum_error(one,['u'])
    model.add_all_qubit_quantum_error(two,['cx'])
    return model


def compiled(circuit,seed=0):
    return transpile(circuit,basis_gates=['u','cx'],optimization_level=0,seed_transpiler=seed)


def density_matrix(circuit,channel=None,p=0.,seed=0):
    if channel is None:
        psi=Statevector.from_instruction(circuit).data
        return np.outer(psi,psi.conj())
    backend=AerSimulator(method='density_matrix',noise_model=noise_model(channel,p),max_parallel_threads=1)
    executable=compiled(circuit,seed)
    executable.save_density_matrix()
    result=backend.run(executable,shots=1,seed_simulator=seed).result()
    if not result.success:
        raise RuntimeError('Aer simulation failed.')
    return np.asarray(result.data(0)['density_matrix'])


def observables(n):
    pairs=((0,1),) if n==2 else ((0,1),(1,2),(0,2))
    return {name:pauli_action(n,terms)(np.eye(1<<n,dtype=complex)).T
            for name,terms in zip(('Z0','Ztot','Xtot','Ytot','Q'),default_targets(n,pairs))}


def compare(target,learned,scale=1.,seed=0):
    if target.num_qubits!=learned.num_qubits or not np.isfinite(scale):
        raise ValueError('Circuits must have the same size and scale must be finite.')
    n=target.num_qubits
    psi=Statevector.from_instruction(target).data
    ops=observables(n)
    truth={key:float(np.vdot(psi,op@psi).real) for key,op in ops.items()}
    rows=[]; densities={}
    for channel in (None,*CHANNELS):
        p=0. if channel is None else (.005 if channel=='bit_flip' else .01)
        for name,circuit,a in [('target',target,1.),('learned',learned,float(scale))]:
            rho=density_matrix(circuit,channel,p,seed)
            label=channel or 'ideal'
            densities[f'{name}_{label}']=rho
            row={'circuit':name,'channel':label,'p':p,'scale':a,
                 'state_fidelity':float(np.clip(np.vdot(psi,rho@psi).real,0,1)),
                 'trace':float(np.trace(rho).real),'purity':float(np.trace(rho@rho).real)}
            for key,op in ops.items():
                value=float(np.trace(rho@op).real)
                row.update({key+'_reference':truth[key],key+'_raw':value,key+'_scaled':a*value,
                            key+'_raw_abs_error':abs(value-truth[key]),key+'_scaled_abs_error':abs(a*value-truth[key])})
            rows.append(row)
    circuits={}
    for name,c in [('target',target),('learned',learned)]:
        t=compiled(c,seed)
        circuits[name]={'logical_ops':dict(c.count_ops()),'basis_ops':dict(t.count_ops()),'basis_depth':t.depth()}
    return rows,densities,circuits

