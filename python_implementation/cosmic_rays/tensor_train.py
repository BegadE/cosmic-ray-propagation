"""Small, explicit PyTorch tensor trains and a two-site DMRG linear solver.

Operators are sums of Kronecker products. Environments are contracted core by
core: neither the global matrix nor a dense global optimization frame is built.
Only the reduced two-core systems may be assembled (up to 512 unknowns).
"""

import numpy as np
import torch
from scipy.sparse.linalg import LinearOperator, cg

DTYPE = torch.float64


def tensor(value):
    return torch.as_tensor(value, dtype=DTYPE)


def full(cores):
    """Reconstruct only for small verification grids and final visualization."""
    result = cores[0]
    for core in cores[1:]:
        result = torch.tensordot(result, core, dims=([-1], [0]))
    return result.squeeze(0).squeeze(-1)


def ranks(cores):
    return [1] + [g.shape[-1] for g in cores]


def scale(cores, value):
    return [cores[0] * value] + [g.clone() for g in cores[1:]]


def add(a, b):
    result = [torch.cat((a[0], b[0]), dim=2)]
    for ga, gb in zip(a[1:-1], b[1:-1]):
        core = torch.zeros((ga.shape[0] + gb.shape[0], ga.shape[1],
                            ga.shape[2] + gb.shape[2]), dtype=DTYPE)
        core[:ga.shape[0], :, :ga.shape[2]] = ga
        core[ga.shape[0]:, :, ga.shape[2]:] = gb
        result.append(core)
    result.append(torch.cat((a[-1], b[-1]), dim=0))
    return result


def right_orthogonalize(cores):
    for k in range(len(cores) - 1, 0, -1):
        left, n, right = cores[k].shape
        q, r = torch.linalg.qr(cores[k].reshape(left, n * right).T, mode="reduced")
        cores[k] = q.T.reshape(-1, n, right)
        cores[k - 1] = torch.einsum("aib,bc->aic", cores[k - 1], r.T)


def norm(cores):
    work = [g.clone() for g in cores]
    right_orthogonalize(work)
    return float(torch.linalg.vector_norm(work[0]))


def retained_rank(singular, tolerance, max_rank, strict=False):
    tails = torch.cat((torch.cumsum(singular.flip(0) ** 2, 0).flip(0), tensor([0.])))
    acceptable = torch.nonzero(tails[1:] <= tolerance ** 2 * tails[0]).flatten()
    rank = int(acceptable[0]) + 1 if len(acceptable) else len(singular)
    if strict and rank > max_rank:
        raise RuntimeError(f"TT rounding needs rank {rank} to meet tolerance {tolerance:.3e}; "
                           f"max_rank={max_rank}. Increase the rank cap.")
    return max(1, min(rank, max_rank))


def rounded(cores, tolerance=1e-12, max_rank=32):
    work = [g.clone() for g in cores]
    right_orthogonalize(work)
    for k in range(len(work) - 1):
        left, n, right = work[k].shape
        u, s, vh = torch.linalg.svd(work[k].reshape(left * n, right), full_matrices=False)
        # Rounding inputs must not silently change the problem to fit a rank cap.
        rank = retained_rank(s, tolerance / np.sqrt(len(work) - 1), max_rank, strict=True)
        work[k] = u[:, :rank].reshape(left, n, rank)
        transfer = s[:rank, None] * vh[:rank]
        work[k + 1] = torch.einsum("ab,bic->aic", transfer, work[k + 1])
    return work


def from_terms(separated, tolerance=1e-12, max_rank=32):
    trains = [[tensor(f).reshape(1, -1, 1) for f in factors] for factors in separated]
    if not trains:
        raise ValueError("At least one separated term is required.")
    result = trains[0]
    for train in trains[1:]:
        result = rounded(add(result, train), tolerance, max_rank)
    return result


def apply(operator, cores):
    """Exact TT application of a sum of coordinate-product matrices."""
    trains = [[torch.einsum("ij,ajb->aib", factor, core)
               for factor, core in zip(term, cores)] for term in operator]
    result = trains[0]
    for train in trains[1:]:
        result = add(result, train)
    return result


def relative_residual(operator, cores, rhs):
    # Subtract trains before taking a norm, avoiding cancellation in ||Ax-b||².
    return norm(add(apply(operator, cores), scale(rhs, -1))) / norm(rhs)


def environments(x, other, k, matrices=None):
    """Contract fixed cores to the left and right of the free pair k,k+1."""
    left = torch.ones((1, 1), dtype=DTYPE)
    right = left.clone()
    for j in range(k):
        transformed = other[j] if matrices is None else torch.einsum(
            "ij,ajb->aib", matrices[j], other[j])
        left = torch.einsum("ab,aic,bid->cd", left, x[j], transformed)
    for j in range(len(x) - 1, k + 1, -1):
        transformed = other[j] if matrices is None else torch.einsum(
            "ij,ajb->aib", matrices[j], other[j])
        right = torch.einsum("aic,bid,cd->ab", x[j], transformed, right)
    return left, right


def local_solve(factors, rhs, initial, tolerance):
    shape = rhs.shape
    size = rhs.numel()
    if size <= 512:
        matrix = torch.zeros((size, size), dtype=DTYPE)
        for left, first, second, right in factors:
            matrix += torch.einsum("ab,ij,kl,cd->aikcbjld",
                                   left, first, second, right).reshape(size, size)
        return torch.linalg.solve(matrix, rhs.reshape(-1)).reshape(shape)

    # Large local systems use a matrix-free SPD solve with a diagonal preconditioner.
    def matvec(vector):
        value = tensor(vector).reshape(shape)
        result = torch.zeros_like(value)
        for left, first, second, right in factors:
            temp = torch.einsum("ab,bjld->ajld", left, value)
            temp = torch.einsum("ij,ajld->aild", first, temp)
            temp = torch.einsum("kl,aild->aikd", second, temp)
            result += torch.einsum("cd,aikd->aikc", right, temp)
        return result.reshape(-1).numpy()

    diagonal = sum(torch.einsum("a,i,k,c->aikc", *(f.diag() for f in term))
                   for term in factors).reshape(-1).numpy()
    operator = LinearOperator((size, size), matvec=matvec, dtype=np.float64)
    preconditioner = LinearOperator((size, size), matvec=lambda v: v / diagonal,
                                    dtype=np.float64)
    value, info = cg(operator, rhs.reshape(-1).numpy(), x0=initial.reshape(-1).numpy(),
                     M=preconditioner, rtol=tolerance, atol=0, maxiter=1000)
    if info != 0:
        raise RuntimeError(f"Local conjugate-gradient solve failed: info={info}.")
    return tensor(value).reshape(shape)


def dmrg_solve(operator, rhs, initial, tolerance=1e-9, max_rank=64, max_sweeps=12):
    """Minimize 0.5*x.T*A*x - f.T*x by two-site sweeps, for SPD A.

    Return a train and measured residual history. A failed tolerance raises an
    error rather than being silently accepted as a completed time step.
    """
    rhs_norm = norm(rhs)
    if rhs_norm == 0:
        return scale(rhs, 0), [0.0]
    x = [g.clone() for g in (rhs if norm(initial) == 0 else initial)]
    right_orthogonalize(x)
    history = []
    for _ in range(max_sweeps):
        for direction in (1, -1):
            order = range(len(x) - 1) if direction == 1 else reversed(range(len(x) - 1))
            for k in order:
                factors = []
                for term in operator:
                    left, right = environments(x, x, k, term)
                    factors.append((left, term[k], term[k + 1], right))
                left, right = environments(x, rhs, k)
                local_rhs = torch.einsum("ab,bie,ejd,cd->aijc",
                                         left, rhs[k], rhs[k + 1], right)
                initial_pair = torch.einsum("aib,bjc->aijc", x[k], x[k + 1])
                pair = local_solve(factors, local_rhs, initial_pair, tolerance * 0.0001)
                a, n, m, b = pair.shape
                u, s, vh = torch.linalg.svd(pair.reshape(a * n, m * b), full_matrices=False)
                rank = retained_rank(s, tolerance * 0.0001, max_rank)
                if direction == 1:
                    x[k] = u[:, :rank].reshape(a, n, rank)
                    x[k + 1] = (s[:rank, None] * vh[:rank]).reshape(rank, m, b)
                else:
                    x[k] = (u[:, :rank] * s[:rank]).reshape(a, n, rank)
                    x[k + 1] = vh[:rank].reshape(rank, m, b)
        residual = relative_residual(operator, x, rhs)
        history.append(residual)
        if residual <= tolerance:
            return x, history
    raise RuntimeError(f"DMRG did not converge: residual={history[-1]:.3e}, "
                       f"rank={ranks(x)}, cap={max_rank}. Increase ranks or sweeps.")
