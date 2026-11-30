"""Numerical core extracted from QCL-improved.ipynb (code cell 6).

Function/class bodies retained, except an unreachable `return action` removed.
Original input/rotation conventions and the analytic adjoint gradient are preserved.
See docs/NUMERICAL_NOTES.md for the separately packaged data-order conversion.
"""
import math
import time
import numpy as np
from scipy.optimize import minimize
from scipy.sparse import coo_matrix

def apply_one(states, gate, qubit):
    """Apply a 2x2 gate to row-wise states; qubit 0 is the LSB."""
    v = states.reshape(states.shape[0], -1, 2, 1 << qubit)
    out = np.empty_like(v)
    out[:, :, 0, :] = gate[0, 0] * v[:, :, 0, :] + gate[0, 1] * v[:, :, 1, :]
    out[:, :, 1, :] = gate[1, 0] * v[:, :, 0, :] + gate[1, 1] * v[:, :, 1, :]
    return out.reshape(states.shape)


def fused_rotations(angles, derivatives=False):
    """RX(t2) RZ(t1) RX(t0), matching Qulacs exp(+i*t*P/2)."""
    a, b, c = angles
    def rx(t):
        co, si = np.cos(t / 2), 1j * np.sin(t / 2)
        return np.array([[co, si], [si, co]])
    r0, r2 = rx(a), rx(c)
    r1 = np.diag(np.exp(0.5j * b * np.array([1, -1])))
    gate = r2 @ r1 @ r0
    if not derivatives:
        return gate
    px = np.array([[0, 1], [1, 0]])
    pz = np.diag([1, -1])
    deriv = np.array([r2 @ r1 @ (0.5j * px @ r0),
                      r2 @ (0.5j * pz @ r1) @ r0,
                      0.5j * px @ gate])
    return gate, deriv


def input_basis(n):
    """Exact symmetric input subspace; no SVD, truncation or reduced sample set."""
    if n < 2 or n % 2:
        raise ValueError('This encoding supports even nqubit >= 2 (2, 4, 6, 8, ...).')
    m = n // 2
    counts = [(a, b) for a in range(m + 1) for b in range(m + 1)]
    basis = np.zeros((len(counts), 1 << n), dtype=np.complex128)
    for j in range(1 << n):
        a = sum((j >> q) & 1 for q in range(0, n, 2))
        b = sum((j >> q) & 1 for q in range(1, n, 2))
        basis[a * (m + 1) + b, j] = 1 / math.sqrt(math.comb(m, a) * math.comb(m, b))
    return basis, counts


def input_coefficients(xs, n):
    xs = np.atleast_1d(np.asarray(xs, dtype=float))
    if xs.ndim != 1 or not np.isfinite(xs).all() or np.any(np.abs(xs) > 1):
        raise ValueError('x must be a finite 1-D array in [-1, 1].')
    m = n // 2
    ay, az = np.arcsin(xs) / 2, np.arccos(xs ** 2) / 2
    cy, sy = np.cos(ay), np.sin(ay)
    e0, e1 = cy * np.exp(-1j * az), sy * np.exp(1j * az)
    o0 = np.cos(az) * cy - 1j * np.sin(az) * sy
    o1 = np.cos(az) * sy - 1j * np.sin(az) * cy
    return np.stack([math.sqrt(math.comb(m, a) * math.comb(m, b)) *
                     e0 ** (m-a) * e1 ** a * o0 ** (m-b) * o1 ** b
                     for a in range(m+1) for b in range(m+1)], axis=1)


def pauli_action(n, terms):
    """Precompute permutation/phase arrays for a real sum of Pauli strings.

    terms: [(real_coefficient, {qubit: 'X'/'Y'/'Z'}), ...]
    """
    idx = np.arange(1 << n)
    compiled = []
    for coefficient, ops in terms:
        if not np.isreal(coefficient) or not np.isfinite(coefficient):
            raise ValueError('Observable coefficients must be finite and real.')
        flip = 0
        phase = np.full(1 << n, coefficient, dtype=complex)
        for q, axis in ops.items():
            if not isinstance(q, (int, np.integer)) or not 0 <= q < n or axis not in ('X', 'Y', 'Z'):
                raise ValueError(f'Invalid Pauli operator: {q}: {axis}')
            if axis in ('X', 'Y'):
                flip ^= 1 << q
            # phase as a function of OUTPUT basis index
            if axis == 'Y':
                phase *= -1j * (1 - 2 * ((idx >> q) & 1))
            elif axis == 'Z':
                phase *= 1 - 2 * ((idx >> q) & 1)
        compiled.append((idx ^ flip, phase))
    if all(np.array_equal(permutation, idx) for permutation, _ in compiled):
        diagonal = sum((phase for _, phase in compiled), np.zeros(1 << n, dtype=complex))
        return lambda states: states * diagonal
    matrix = coo_matrix((np.concatenate([phase for _, phase in compiled]),
                        (np.tile(idx, len(compiled)), np.concatenate([p for p, _ in compiled]))),
                       shape=(1 << n, 1 << n)).tocsr()
    matrix.eliminate_zeros()
    return lambda states: matrix.dot(states.T).T


def default_targets(n, correlation_pairs=((0, 1),)):
    """Original five targets, with totals over all n qubits.

    For n>2 explicitly confirm correlation_pairs against your data generator.
    """
    return [[(1.0, {0: 'Z'})],
            [(1.0, {q: 'Z'}) for q in range(n)],
            [(1.0, {q: 'X'}) for q in range(n)],
            [(1.0, {q: 'Y'}) for q in range(n)],
            [(1.0, {q: axis, r: axis}) for q, r in correlation_pairs
             for axis in ('X', 'Y', 'Z')]]


class FastQCL:
    """complex128 exact input-subspace simulator + analytic adjoint gradient.

    evolution is a length-2**n diagonal or a (2**n,2**n) dense matrix.
    No normalization is inserted: even the rounded original diagonal is retained.
    """
    def __init__(self, n, depth, evolution, xs, targets, weights=None, target_terms=None):
        self.n, self.depth = int(n), int(depth)
        if self.n != n or self.depth != depth or self.depth < 1:
            raise ValueError('n and depth must be integers; depth must be positive.')
        self.basis, self.counts = input_basis(self.n)
        self.rank, self.dim = self.basis.shape
        self.parameter_count = 3 * self.n * self.depth
        self.xs = np.atleast_1d(np.asarray(xs, dtype=float)).copy()
        self.coeff = input_coefficients(self.xs, self.n)
        self.features = (self.coeff.conj()[:, :, None] * self.coeff[:, None, :]).reshape(len(self.xs), -1)
        self.target_terms = default_targets(self.n) if target_terms is None else target_terms
        self.actions = [pauli_action(self.n, terms) for terms in self.target_terms]
        self.targets = np.asarray(targets, dtype=float).copy()
        if self.targets.shape != (len(self.xs), len(self.actions)) or not np.isfinite(self.targets).all() or not len(self.xs):
            raise ValueError('targets must be finite, shape (number of x samples, number of targets).')
        self.weights = np.asarray([10., 2., 2., 2., 4.] if weights is None else weights, dtype=float)
        if self.weights.shape != (len(self.actions),) or not np.isfinite(self.weights).all() or np.any(self.weights < 0) or not np.any(self.weights):
            raise ValueError('weights must be finite, nonnegative, and have one entry per target.')
        ev = np.asarray(evolution, dtype=np.complex128)
        if not np.isfinite(ev).all():
            raise ValueError('Non-finite evolution operator.')
        if ev.shape == (self.dim, self.dim):
            if np.count_nonzero(ev - np.diag(np.diag(ev))) == 0:
                ev = np.diag(ev)
        if ev.shape not in ((self.dim,), (self.dim, self.dim)):
            raise ValueError(f'{self.n} qubits require a ({self.dim},) diagonal or ({self.dim},{self.dim}) matrix, got {ev.shape}.')
        self.evolution = ev.copy()
        self.diagonal = ev.ndim == 1
        self.evolution_forward = ev if self.diagonal else np.ascontiguousarray(ev.T)
        self.evolution_adjoint = ev.conj() if self.diagonal else np.ascontiguousarray(ev.conj())
        self._cached_p = None
        self._cached_result = None

    def _evolve(self, states, adjoint=False):
        mat = self.evolution_adjoint if adjoint else self.evolution_forward
        return states * mat if self.diagonal else states @ mat

    def _forward(self, theta, need_grad=False):
        theta = np.asarray(theta, dtype=float)
        if theta.shape != (self.parameter_count,) or not np.isfinite(theta).all():
            raise ValueError(f'theta must be a finite vector of length {self.parameter_count}.')
        states = self.basis
        tape = []
        k = 0
        for layer in range(self.depth):
            states = self._evolve(states)
            for q in range(self.n):
                if need_grad:
                    gate, deriv = fused_rotations(theta[k:k+3], True)
                    tape.append((q, states, gate, deriv))
                else:
                    gate = fused_rotations(theta[k:k+3])
                states = apply_one(states, gate, q)
                k += 3
        return states, tape

    def _expectations(self, states, features, actions):
        operated = [action(states) for action in actions]
        matrices = np.stack([states.conj() @ other.T for other in operated])
        values = (features @ matrices.reshape(len(actions), -1).T).real
        return values, operated

    def value_grad(self, params):
        params = np.asarray(params, dtype=float)
        if params.shape != (self.parameter_count + 1,) or not np.isfinite(params).all():
            raise ValueError(f'params must have {self.parameter_count+1} finite elements.')
        if self._cached_p is not None and np.array_equal(params, self._cached_p):
            return self._cached_result[0], self._cached_result[1].copy()
        a = params[-1]
        states, tape = self._forward(params[:-1], True)
        raw, operated = self._expectations(states, self.features, self.actions)
        residual = a * raw - self.targets
        weighted = residual * self.weights / len(self.xs)
        loss = float(np.sum(residual * weighted))
        grad = np.empty_like(params)
        grad[-1] = 2 * np.sum(weighted * raw)
        factors = self.features.T @ (2 * a * weighted)
        adjoint = np.zeros_like(states)
        for k, other in enumerate(operated):
            adjoint += factors[:, k].reshape(self.rank, self.rank) @ other
        k = self.parameter_count
        for q, before, gate, deriv in reversed(tape):
            k -= 3
            v = before.reshape(self.rank, -1, 2, 1 << q)
            w = adjoint.reshape(v.shape)
            # Contract all states and spectator bits just once for all 3 derivatives.
            bra = w.transpose(2, 0, 1, 3).reshape(2, -1).conj()
            ket = v.transpose(2, 0, 1, 3).reshape(2, -1)
            small = bra @ ket.T
            grad[k:k+3] = 2 * np.einsum('ij,tij->t', small, deriv).real
            adjoint = apply_one(adjoint, gate.conj().T, q)
            if q == 0:
                adjoint = self._evolve(adjoint, True)
        self._cached_p = params.copy()
        self._cached_result = (loss, grad.copy())
        return loss, grad

    def loss(self, params):
        """Loss only, for independent finite-difference checking or Nelder-Mead."""
        params = np.asarray(params, dtype=float)
        if params.shape != (self.parameter_count + 1,) or not np.isfinite(params).all():
            raise ValueError('Invalid parameter vector.')
        states, _ = self._forward(params[:-1])
        raw, _ = self._expectations(states, self.features, self.actions)
        return float(np.sum(self.weights * np.mean((params[-1] * raw - self.targets) ** 2, axis=0)))

    def predict(self, xs, theta, a=1.0, target_terms=None):
        coeff = input_coefficients(xs, self.n)
        features = (coeff.conj()[:, :, None] * coeff[:, None, :]).reshape(len(coeff), -1)
        states, _ = self._forward(theta)
        actions = self.actions if target_terms is None else [pauli_action(self.n, t) for t in target_terms]
        raw, _ = self._expectations(states, features, actions)
        return a * raw

    def statevectors(self, xs, theta):
        states, _ = self._forward(theta)
        return input_coefficients(xs, self.n) @ states


def check_gradient(model, params, checks=12, step=1e-6, seed=123):
    _, analytic = model.value_grad(params)
    rng = np.random.default_rng(seed)
    indices = np.unique(np.r_[rng.choice(len(params)-1, min(checks, len(params)-1), replace=False), len(params)-1])
    errors = []
    for i in indices:
        plus, minus = np.array(params, copy=True), np.array(params, copy=True)
        plus[i] += step
        minus[i] -= step
        numeric = (model.loss(plus) - model.loss(minus)) / (2 * step)
        errors.append(abs(numeric - analytic[i]) / max(1., abs(numeric), abs(analytic[i])))
    error = float(max(errors))
    if error > 2e-6:
        raise AssertionError(f'Gradient relative/scaled error {error:.3e} exceeds tolerance.')
    return error


def fit_qcl(model, initial, restarts=15, maxiter=2000, maxfun=5000,
            seed=0, target_loss=None, log_every=100):
    """Same 15-start default as original. No extra objective calls for logging."""
    if restarts < 1:
        raise ValueError('restarts must be >= 1.')
    rng = np.random.default_rng(seed)
    best, history = None, []
    for restart in range(restarts):
        p0 = np.asarray(initial, dtype=float).copy() if restart == 0 else np.r_[rng.uniform(0, 2*np.pi, model.parameter_count), 1.]
        calls, start = 0, time.perf_counter()
        incumbent = [np.inf, None]
        def objective(p):
            nonlocal calls
            value, grad = model.value_grad(p)
            calls += 1
            if value < incumbent[0]:
                incumbent[:] = [value, p.copy()]
            if log_every and calls % log_every == 0:
                print(f'  eval={calls:5d}, loss={value:.8g}, elapsed={time.perf_counter()-start:.2f}s')
            return value, grad
        result = minimize(objective, p0, method='L-BFGS-B', jac=True,
                          options={'maxiter': maxiter, 'maxfun': maxfun, 'maxls': 30,
                                   'ftol': 1e-12, 'gtol': 1e-7, 'maxcor': 20})
        # Preserve the best evaluated point, even if a line search fails.
        if incumbent[0] < result.fun:
            result.x = incumbent[1]
            result.fun, result.jac = model.value_grad(result.x)
        elapsed = time.perf_counter() - start
        history.append({'restart': restart+1, 'loss': float(result.fun), 'nfev': result.nfev,
                        'seconds': elapsed, 'success': bool(result.success), 'message': str(result.message)})
        print(f'Restart {restart+1}/{restarts}: loss={result.fun:.9g}, evals={result.nfev}, time={elapsed:.2f}s; {result.message}')
        if best is None or result.fun < best.fun:
            best = result
        if target_loss is not None and best.fun <= target_loss:
            break
    return best, history
