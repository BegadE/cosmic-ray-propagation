"""Shared finite-difference stencils and the integrated energy CN update."""

import numpy as np
from scipy import sparse


def spatial_matrices(grid):
    matrices = []
    for length in grid.lengths:
        h = length / (grid.n + 1)
        matrices.append(sparse.diags([np.ones(grid.n - 1), -2 * np.ones(grid.n),
                                      np.ones(grid.n - 1)], [-1, 0, 1], format="csc") / h ** 2)
    return matrices


def spatial_laplacian(grid):
    identity = sparse.eye(grid.n, format="csc")
    result = sparse.csc_matrix((grid.n ** 3, grid.n ** 3))
    for axis, laplacian in enumerate(spatial_matrices(grid)):
        factors = [identity, identity, identity]
        factors[axis] = laplacian
        result += sparse.kron(sparse.kron(factors[0], factors[1]), factors[2], format="csc")
    return result


def cooling_coefficients(grid, model, duration):
    widths = np.diff(grid.nodes)
    return (duration * model.loss(grid.nodes[:-1]) / widths,
            duration * model.loss(grid.nodes[1:]) / widths)


def cool_numpy(values, c, u):
    """Solve the upper bidiagonal system along the last axis.

    (1+c_q) N'_q + (1-u_q) N'_{q+1}
      = (1-c_q) N_q + (1+u_q) N_{q+1}.
    The omitted value at E_max is zero. No condition is imposed at E_min.
    """
    rhs = (1 - c) * values
    rhs[..., :-1] += (1 + u[:-1]) * values[..., 1:]
    updated = np.empty_like(values)
    updated[..., -1] = rhs[..., -1] / (1 + c[-1])
    for q in range(len(c) - 2, -1, -1):
        updated[..., q] = (rhs[..., q] - (1 - u[q]) * updated[..., q + 1]) / (1 + c[q])
    return updated


class FullStepper:
    """Sparse diffusion solves, reused for the two half steps at each time."""

    def __init__(self, grid, model, dt):
        self.grid = grid
        laplacian = spatial_laplacian(grid)
        identity = sparse.eye(grid.n ** 3, format="csc")
        self.solves, self.right = [], []
        cached = {}
        # CN has tau/2; a diffusion half step has tau = dt/2.
        for coefficient in model.diffusion(grid.energy):
            if coefficient not in cached:
                a = identity - dt / 4 * coefficient * laplacian
                b = identity + dt / 4 * coefficient * laplacian
                cached[coefficient] = (sparse.linalg.splu(a), b)
            solve, right = cached[coefficient]
            self.solves.append(solve)
            self.right.append(right)
        self.c, self.u = cooling_coefficients(grid, model, dt)
        self.has_cooling = model.cooling > 0

    def diffuse(self, values):
        flat = values.reshape(-1, self.grid.m)
        updated = np.empty_like(flat)
        for q, (factor, right) in enumerate(zip(self.solves, self.right)):
            updated[:, q] = factor.solve(right @ flat[:, q])
        return updated.reshape(self.grid.shape)

    def step(self, values, source, dt):
        if source is not None:
            values = values + dt / 2 * source
        values = self.diffuse(values)
        if self.has_cooling:
            values = cool_numpy(values, self.c, self.u)
        values = self.diffuse(values)
        if source is not None:
            values = values + dt / 2 * source
        return values
