"""Matched Strang/CN evolutions in full-grid and tensor-train representations."""

from dataclasses import dataclass
from time import perf_counter

import numpy as np
import torch

from . import tensor_train as tt
from .model import dense_sum, terms
from .operators import FullStepper, cooling_coefficients, spatial_matrices


@dataclass
class Run:
    values: np.ndarray | None
    setup_seconds: float
    evolution_seconds: float
    state_bytes: int
    history: list
    state: object = None


class TTStepper:
    def __init__(self, grid, model, dt, tolerance, max_rank):
        self.tolerance = tolerance
        self.max_rank = max_rank
        identity = [torch.eye(n, dtype=tt.DTYPE) for n in grid.shape]
        diffusion = []
        for axis, laplacian in enumerate(spatial_matrices(grid)):
            factors = [g.clone() for g in identity]
            factors[axis] = tt.tensor(laplacian.toarray())
            factors[-1] = torch.diag(tt.tensor(model.diffusion(grid.energy)))
            diffusion.append(factors)
        self.a = [identity] + [self.scaled_operator(term, -dt / 4) for term in diffusion]
        self.b = [identity] + [self.scaled_operator(term, dt / 4) for term in diffusion]
        self.c, self.u = (tt.tensor(v) for v in cooling_coefficients(grid, model, dt))
        self.has_cooling = model.cooling > 0
        self.last_residual = 0.0
        self.last_sweeps = 0

    @staticmethod
    def scaled_operator(term, coefficient):
        return [term[0] * coefficient] + term[1:]

    def compress(self, cores):
        return tt.rounded(cores, self.tolerance * 0.0001, self.max_rank)

    def diffuse(self, cores):
        # Keep the exact RHS train for the solve and its residual check.
        rhs = tt.apply(self.b, cores)
        cores, history = tt.dmrg_solve(self.a, rhs, cores, self.tolerance, self.max_rank)
        self.last_residual = max(self.last_residual, history[-1])
        self.last_sweeps += len(history)
        return cores

    def cool(self, cores):
        result = [g.clone() for g in cores]
        energy = result[-1][:, :, 0]
        rhs = (1 - self.c) * energy
        rhs[:, :-1] += (1 + self.u[:-1]) * energy[:, 1:]
        updated = torch.empty_like(energy)
        updated[:, -1] = rhs[:, -1] / (1 + self.c[-1])
        for q in range(energy.shape[1] - 2, -1, -1):
            updated[:, q] = (rhs[:, q] - (1 - self.u[q]) * updated[:, q + 1]) / (1 + self.c[q])
        result[-1] = updated[:, :, None]
        return result

    def step(self, cores, source, dt):
        self.last_residual, self.last_sweeps = 0.0, 0
        if source is not None:
            cores = self.compress(tt.add(cores, tt.scale(source, dt / 2)))
        cores = self.diffuse(cores)
        if self.has_cooling:
            cores = self.cool(cores)
        cores = self.diffuse(cores)
        if source is not None:
            cores = self.compress(tt.add(cores, tt.scale(source, dt / 2)))
        return cores


class MPOStepper(TTStepper):
    """Same TT density and cooling, with MPO diffusion operators."""
    def __init__(self, grid, model, dt, tolerance, max_rank):
        from . import mpo
        self.tolerance, self.max_rank = tolerance, max_rank
        self.a = mpo.diffusion_operator(grid, model, -dt / 4)
        self.b = mpo.diffusion_operator(grid, model, dt / 4)
        self.c, self.u = (tt.tensor(v) for v in cooling_coefficients(grid, model, dt))
        self.has_cooling = model.cooling > 0
        self.last_residual, self.last_sweeps = 0.0, 0

    def diffuse(self, cores):
        from . import mpo
        rhs = mpo.apply(self.b, cores)
        cores, history = mpo.solve(self.a, rhs, cores, self.tolerance, self.max_rank)
        self.last_residual = max(self.last_residual, history[-1])
        self.last_sweeps += len(history)
        return cores


class QTTStepper(MPOStepper):
    """Binary MPO diffusion and the identical energy CN map in QTT form."""
    def __init__(self, grid, model, dt, tolerance, max_rank):
        from . import qtt
        from .operators import cool_numpy
        super().__init__(grid, model, dt, tolerance, max_rank)
        self.a = qtt.operator(self.a)
        self.b = qtt.operator(self.b)
        if self.has_cooling:
            # Each row of eye is an input basis vector. Transpose to obtain
            # the linear map's usual (output row, input column) convention.
            energy_map = cool_numpy(np.eye(grid.m), self.c.numpy(), self.u.numpy()).T
            factors = [torch.eye(n, dtype=tt.DTYPE).reshape(1, n, n, 1)
                       for n in grid.shape[:-1]]
            factors.append(tt.tensor(energy_map).reshape(1, grid.m, grid.m, 1))
            self.cooling_map = qtt.operator(factors)

    def cool(self, cores):
        from . import mpo
        return self.compress(mpo.apply(self.cooling_map, cores))


def evolve(grid, model, case="multimode", final_time=0.2, steps=20,
           backend="full", tolerance=1e-9, max_rank=64, reconstruct=True,
           on_snapshot=None):
    """Evolve one initial condition, optionally inspecting complete time steps.

    on_snapshot(step, time, state) also receives the initial state. It must
    not modify state. Copy cores in the callback if they will be saved.
    Snapshot work is for visualization, not solver benchmarking.
    """
    if not np.isfinite(final_time) or final_time <= 0 or backend not in ("full", "tt", "mpo", "qtt"):
        raise ValueError("Use a finite positive time and backend 'full', 'tt', 'mpo', or 'qtt'.")
    if not isinstance(steps, (int, np.integer)) or steps < 1:
        raise ValueError("The number of steps must be a positive integer.")
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("Tolerance must be finite and positive.")
    if not isinstance(max_rank, (int, np.integer)) or max_rank < 1:
        raise ValueError("Maximum rank must be a positive integer.")
    dt = final_time / steps
    started = perf_counter()
    initial = terms(grid, model, case)
    if backend == "full":
        state = dense_sum(initial, grid.shape)
        stepper = FullStepper(grid, model, dt)
    else:
        state = tt.from_terms(initial, tolerance * 0.0001, max_rank)
        if backend == "qtt":
            from . import qtt
            state = qtt.vector(state, tolerance * .0001, max_rank)
        stepper_class = {"tt": TTStepper, "mpo": MPOStepper, "qtt": QTTStepper}[backend]
        stepper = stepper_class(grid, model, dt, tolerance, max_rank)
    setup_seconds = perf_counter() - started
    history = []
    if on_snapshot is not None:
        on_snapshot(0, 0.0, state)
    started = perf_counter()
    for step in range(steps):
        state = stepper.step(state, None, dt)
        record = {"time": (step + 1) * dt}
        if backend != "full":
            record.update(ranks=tt.ranks(state), residual=stepper.last_residual,
                          sweeps=stepper.last_sweeps,
                          state_bytes=sum(g.numel() * g.element_size() for g in state))
        history.append(record)
        if on_snapshot is not None:
            on_snapshot(step + 1, record["time"], state)
    evolution_seconds = perf_counter() - started
    if backend != "full":
        state_bytes = sum(g.numel() * g.element_size() for g in state)
        # Reconstruction is outside solver timing and only used on manageable grids.
        values = tt.full(state).numpy().reshape(grid.shape) if reconstruct else None
    else:
        state_bytes, values = state.nbytes, state
    return Run(values, setup_seconds, evolution_seconds, state_bytes, history, state)
