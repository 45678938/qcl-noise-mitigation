"""Qiskit circuits with explicit little-endian (qubit 0 = LSB) conventions."""
import numpy as np
from qiskit import QuantumCircuit


def encode(n,x):
    if n not in (2,3) or not np.isfinite(x) or abs(x)>1:
        raise ValueError('This circuit interface supports 2/3 qubits and finite x in [-1,1].')
    circuit=QuantumCircuit(n)
    for q in range(n):
        circuit.ry(float(np.arcsin(x)),q)
        if q%2==0:
            circuit.rz(float(np.arccos(x*x)),q)
        else:
            circuit.rx(float(np.arccos(x*x)),q)
    return circuit


def heisenberg(n,x,steps,delta=0.1):
    if type(steps) is not int or steps<0 or not np.isfinite(delta):
        raise ValueError('steps must be a nonnegative integer; delta must be finite.')
    circuit=encode(n,x)
    alpha=float(np.arctan(delta))
    for _ in range(steps):
        if n==2:
            # Reverse the matrix-product factors in d.ipynb into gate execution order.
            circuit.cx(0,1)
            circuit.rz(-alpha,1)
            circuit.h(0)
            circuit.cx(0,1)
            circuit.rz(alpha,1)
            circuit.rz(-alpha,0)
            circuit.cx(0,1)
            circuit.h(0)
            circuit.cx(0,1)
        else:
            # Exactly the gate order in 3qubit-Heisenberg.ipynb.
            for q,r in [(0,1),(1,2),(0,2)]:
                circuit.cx(q,r)
                circuit.h(q)
                circuit.cx(q,r)
                circuit.rz(-alpha,q)
                circuit.rz(alpha,r)
                circuit.cx(q,r)
                circuit.h(q)
                circuit.rz(-alpha,r)
                circuit.cx(q,r)
        circuit.barrier()
    return circuit


def learned_two(x,theta,evolution):
    theta=np.asarray(theta,dtype=float)
    ev=np.asarray(evolution,dtype=complex)
    if theta.ndim!=1 or len(theta)%6 or not np.isfinite(theta).all():
        raise ValueError('theta must contain 6 finite angles per layer.')
    if ev.shape!=(4,) or not np.allclose(abs(ev),1,atol=1e-12,rtol=0):
        raise ValueError('Noise export requires the unitary_phase entangler, not rounded amplitudes.')
    phi=-float(np.angle(ev[0]))
    expected=np.exp(-1j*phi*np.array([1,-1,-1,1]))
    if not np.allclose(ev,expected,atol=1e-12,rtol=0):
        raise ValueError('Only the packaged ZZ entangler is supported by this circuit exporter.')
    circuit=encode(2,x)
    k=0
    for _ in range(len(theta)//6):
        circuit.cx(0,1); circuit.rz(2*phi,1); circuit.cx(0,1)
        for q in range(2):
            circuit.rx(-float(theta[k]),q)
            circuit.rz(-float(theta[k+1]),q)
            circuit.rx(-float(theta[k+2]),q)
            k+=3
    return circuit


def learned_three(x,preset):
    theta=np.asarray(preset['theta'],dtype=float)
    if theta.shape!=(18,) or not np.isfinite(theta).all():
        raise ValueError('Stored three-qubit presets require 18 finite angles (D=2).')
    couplings=np.asarray(preset['couplings'],dtype=float)
    if couplings.shape!=(3,) or not np.isfinite(couplings).all() or not np.isfinite(preset['ising_time']):
        raise ValueError('Invalid Ising couplings/time.')
    circuit=encode(3,x)
    k=0
    for _ in range(2):
        for (q,r),coupling in zip([(0,1),(0,2),(1,2)],couplings):
            circuit.cx(q,r)
            circuit.rz(float(2*coupling*preset['ising_time']),r)
            circuit.cx(q,r)
        for q in range(3):
            circuit.rx(-float(theta[k]),q)
            circuit.rz(-float(theta[k+1]),q)
            circuit.rx(-float(theta[k+2]),q)
            k+=3
    return circuit

