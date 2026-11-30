"""Two-qubit targets derived from d.ipynb, with explicit bit-order conversion."""
import numpy as np
from .core import input_basis, input_coefficients, default_targets, pauli_action

X=np.array([[0,1],[1,0]],dtype=complex)
Y=np.array([[0,-1j],[1j,0]],dtype=complex)
Z=np.diag([1,-1]).astype(complex)
I=np.eye(2,dtype=complex)
H=np.array([[1,1],[1,-1]],dtype=complex)/np.sqrt(2)
SWAP=np.eye(4)[[0,2,1,3]]
LEGACY_DIAGONAL=np.array([.56011635-.82841395j,.56011635+.82841395j,
                          .56011635+.82841395j,.56011635-.82841395j])
TARGET_NAMES=['Z0','Ztot','Xtot','Ytot','Q']


def rz(angle):
    return np.diag(np.exp(-0.5j*angle*np.array([1,-1])))


def two_qubit_step(delta=0.1):
    """Original d.ipynb matrix product, transformed from MSB to LSB labels."""
    if not np.isfinite(delta):
        raise ValueError('delta must be finite.')
    alpha=np.arctan(delta)
    z1,x2=np.kron(Z,I),np.kron(I,X)
    cx=0.5*(np.eye(4)+z1)+0.5*(x2-z1@x2)
    h1=np.kron(H,I)
    u=cx@h1@cx@np.kron(rz(-alpha),I)@np.kron(I,rz(alpha))@cx@h1@np.kron(I,rz(-alpha))@cx
    return SWAP@u@SWAP


def entangler(policy='unitary_phase'):
    """Optional preservation of the original rounded (slightly nonunitary) array."""
    if policy=='unitary_phase':
        return np.exp(1j*np.angle(LEGACY_DIAGONAL))
    if policy=='legacy_rounded':
        return LEGACY_DIAGONAL.copy()
    raise ValueError('policy must be unitary_phase or legacy_rounded.')


def two_qubit_data(xs,steps=4,delta=0.1):
    if type(steps) is not int or steps<0:
        raise ValueError('steps must be a nonnegative integer.')
    basis,_=input_basis(2)
    initial=input_coefficients(xs,2)@basis
    evolved=initial@np.linalg.matrix_power(two_qubit_step(delta),steps).T
    terms=default_targets(2)
    columns=[]
    for i,t in enumerate(terms):
        states=evolved if i==0 else initial
        columns.append(np.sum(states.conj()*pauli_action(2,t)(states),axis=1).real)
    return np.column_stack(columns),evolved,initial


def local_predictions(states):
    terms=[[(1.,{q:axis})] for q in range(2) for axis in ('Z','X','Y')]
    return np.column_stack([np.sum(states.conj()*pauli_action(2,t)(states),axis=1).real for t in terms])

