"""Matrix product operators for the same TT density and two-site DMRG solve.

An MPO core has indices (left bond, row, column, right bond). This follows
lecture notation, but uses matrix-free CG above 512 local unknowns so that
fine grids do not require a dense local matrix. No torchtt dependency is needed.
"""
import numpy as np
import torch
from scipy.sparse.linalg import LinearOperator, cg

from . import tensor_train as tt
from .operators import spatial_matrices


def diffusion_operator(grid, model, coefficient):
    """Exact bond-two MPO for I + coefficient * Laplacian * D(E)."""
    cores = []
    for axis, lap in enumerate(spatial_matrices(grid)):
        eye = torch.eye(grid.n, dtype=tt.DTYPE)
        term = coefficient * tt.tensor(lap.toarray())
        if axis == 0:
            core = torch.stack((eye, term), dim=-1).unsqueeze(0)
        else:
            core = torch.zeros((2, grid.n, grid.n, 2), dtype=tt.DTYPE)
            core[0, :, :, 0] = eye
            core[0, :, :, 1] = term
            core[1, :, :, 1] = eye
        cores.append(core)
    cores.append(torch.stack((torch.eye(grid.m, dtype=tt.DTYPE),
                              torch.diag(tt.tensor(model.diffusion(grid.energy)))), dim=0)[..., None])
    return cores


def apply(operator, x):
    return [torch.einsum('aijb,cjd->acibd', a, g).reshape(
        a.shape[0] * g.shape[0], a.shape[1], a.shape[-1] * g.shape[-1])
        for a, g in zip(operator, x)]


def environments(operator, x, k):
    left = torch.ones((1, 1, 1), dtype=tt.DTYPE)
    right = left.clone()
    for j in range(k):
        left = torch.einsum('paq,pir,aijs,qjt->rst', left, x[j], operator[j], x[j])
    for j in range(len(x) - 1, k + 1, -1):
        right = torch.einsum('pir,aijs,qjt,rst->paq', x[j], operator[j], x[j], right)
    return left, right


def local_solve(left, first, second, right, rhs, initial, tolerance):
    shape, size = rhs.shape, rhs.numel()
    if size <= 512:
        matrix = torch.einsum('paq,aijc,chls,rst->pihrqjlt',
                              left, first, second, right).reshape(size, size)
        chol = torch.linalg.cholesky((matrix + matrix.T) / 2)
        return torch.cholesky_solve(rhs.reshape(-1, 1), chol).reshape(shape)

    def matvec(vector):
        value = tt.tensor(vector).reshape(shape)
        temp = torch.einsum('rst,qjlt->rsqjl', right, value)
        temp = torch.einsum('chls,rsqjl->chrqj', second, temp)
        temp = torch.einsum('aijc,chrqj->aihrq', first, temp)
        return torch.einsum('paq,aihrq->pihr', left, temp).reshape(-1).numpy()

    # Diagonal contraction keeps all operator bonds and only diagonal state indices.
    diagonal = torch.einsum(
        'pa,aic,chs,rs->pihr', left.diagonal(dim1=0, dim2=2).T,
        first.diagonal(dim1=1, dim2=2).permute(0, 2, 1),
        second.diagonal(dim1=1, dim2=2).permute(0, 2, 1),
        right.diagonal(dim1=0, dim2=2).T).reshape(-1).numpy()
    op = LinearOperator((size, size), matvec=matvec, dtype=np.float64)
    pre = LinearOperator((size, size), matvec=lambda v: v / diagonal, dtype=np.float64)
    result, info = cg(op, rhs.reshape(-1).numpy(), x0=initial.reshape(-1).numpy(),
                      M=pre, rtol=tolerance, atol=0, maxiter=1000)
    if info:
        raise RuntimeError(f'MPO local CG failed: {info}')
    return tt.tensor(result).reshape(shape)


def solve(operator, rhs, initial, tolerance=1e-9, max_rank=64, max_sweeps=12):
    """Two-site SPD solve with lecture MPO environment contractions."""
    if tt.norm(rhs) == 0:
        return tt.scale(rhs, 0), [0.0]
    x = [c.clone() for c in (initial if tt.norm(initial) else rhs)]
    tt.right_orthogonalize(x)
    history = []
    for _ in range(max_sweeps):
        for forward in (True, False):
            bonds = range(len(x)-1) if forward else reversed(range(len(x)-1))
            for k in bonds:
                left, right = environments(operator, x, k)
                lb, rb = tt.environments(x, rhs, k)
                f = torch.einsum('ab,bie,ejd,cd->aijc', lb, rhs[k], rhs[k+1], rb)
                initial_pair = torch.einsum('aib,bjc->aijc', x[k], x[k+1])
                pair = local_solve(left, operator[k], operator[k+1], right,
                                   f, initial_pair, tolerance * .0001)
                a, n, m, b = pair.shape
                u, s, vh = torch.linalg.svd(pair.reshape(a*n, m*b), full_matrices=False)
                rank = tt.retained_rank(s, tolerance * .0001, max_rank)
                if forward:
                    x[k] = u[:, :rank].reshape(a, n, rank)
                    x[k+1] = (s[:rank, None] * vh[:rank]).reshape(rank, m, b)
                else:
                    x[k] = (u[:, :rank] * s[:rank]).reshape(a, n, rank)
                    x[k+1] = vh[:rank].reshape(rank, m, b)
        residual = tt.norm(tt.add(apply(operator, x), tt.scale(rhs, -1))) / tt.norm(rhs)
        history.append(residual)
        if residual <= tolerance:
            return x, history
    raise RuntimeError(f'MPO DMRG did not converge: {history[-1]:.3e}; ranks={tt.ranks(x)}')
