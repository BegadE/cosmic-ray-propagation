"""Independent spatial, energy, and temporal refinement experiments."""

import numpy as np
from scipy.linalg import expm, solve

from .model import Grid, Model, exact, relative_error, spectrum
from .solvers import evolve


def semidiscrete_reference(grid, model, time):
    """Exact-in-time single-mode solution of the assembled space/energy ODE.

    The matrix exponential is a verification oracle on the small energy grid.
    It is not used by either time-stepping implementation.
    """
    h = np.diff(grid.nodes)
    mass = np.diag(h / 2) + np.diag(h[:-1] / 2, 1)
    loss = model.loss(grid.energy)
    flux = np.diag(-loss) + np.diag(loss[1:], 1)
    eigenvalue = sum(4 / (length / (grid.n + 1)) ** 2
                     * np.sin(np.pi / (2 * (grid.n + 1))) ** 2 for length in grid.lengths)
    generator = solve(mass, flux) - eigenvalue * np.diag(model.diffusion(grid.energy))
    energy = expm(time * generator) @ spectrum(grid.energy, grid)
    spatial = np.multiply.outer(np.sin(np.pi * grid.xyz[0] / grid.lengths[0]),
                                 np.sin(np.pi * grid.xyz[1] / grid.lengths[1]))
    spatial = np.multiply.outer(spatial, np.sin(np.pi * grid.xyz[2] / grid.lengths[2]))
    return spatial[..., None] * energy


def refinement_studies():
    rows = []
    for n in (3, 7, 15):
        grid, model = Grid(n=n, m=8), Model(1)
        numerical = evolve(grid, model, "single", steps=80)
        rows.append(dict(study="space", spacing=1 / (n + 1), n=n, m=8, steps=80,
                         error=relative_error(numerical.values, exact(grid, model, "single", .2), grid)))
    # Negligible diffusion isolates energy error without changing the PDE sign.
    for m in (16, 32, 64, 128):
        grid, model = Grid(n=3, m=m), Model(3, d0=1e-12)
        numerical = evolve(grid, model, "single", steps=200)
        rows.append(dict(study="energy", spacing=np.log(10) / m, n=3, m=m, steps=200,
                         error=relative_error(numerical.values, exact(grid, model, "single", .2), grid)))
    grid, model = Grid(n=4, m=24), Model(3)
    reference = semidiscrete_reference(grid, model, .2)
    for steps in (2, 4, 8, 16):
        numerical = evolve(grid, model, "single", steps=steps)
        rows.append(dict(study="time", spacing=.2 / steps, n=4, m=24, steps=steps,
                         error=relative_error(numerical.values, reference, grid)))
    previous = {}
    for row in rows:
        old = previous.get(row["study"])
        row["order"] = (float(np.log(old["error"] / row["error"])
                              / np.log(old["spacing"] / row["spacing"])) if old else None)
        previous[row["study"]] = row
    return rows
