"""The three PDEs, their grids, and independent analytical benchmarks.

N_t = D(E) * Laplacian(N) + d_E(b(E) * N) + Q.
Spatial faces and the upper energy endpoint have zero density. The lower
energy endpoint is an outflow boundary and remains an unknown.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Model:
    number: int = 3
    d0: float = 0.01
    delta: float = 0.5
    b0: float = 0.1
    e_ref: float = 1.0

    def __post_init__(self):
        if self.number not in (1, 2, 3):
            raise ValueError("Model number must be 1, 2, or 3.")
        if not np.isfinite([self.d0, self.delta, self.b0, self.e_ref]).all():
            raise ValueError("Model parameters must be finite.")
        if self.d0 <= 0 or self.b0 < 0 or self.e_ref <= 0:
            raise ValueError("Require D0 > 0, b0 >= 0, and E_ref > 0.")

    def diffusion(self, energy):
        exponent = 0.0 if self.number == 1 else self.delta
        return self.d0 * (np.asarray(energy) / self.e_ref) ** exponent

    def loss(self, energy):
        return self.cooling * np.asarray(energy) ** 2

    @property
    def cooling(self):
        return self.b0 if self.number == 3 else 0.0


@dataclass(frozen=True)
class Grid:
    n: int = 7
    m: int = 32
    lengths: tuple = (1.0, 1.0, 1.0)
    e_min: float = 1.0
    e_max: float = 10.0
    spacing: str = "log"

    def __post_init__(self):
        if not all(isinstance(count, (int, np.integer)) for count in (self.n, self.m)):
            raise ValueError("Grid counts must be integers.")
        if self.n < 2 or self.m < 2 or len(self.lengths) != 3:
            raise ValueError("Use at least two spatial points and energy intervals.")
        if not np.isfinite([*self.lengths, self.e_min, self.e_max]).all():
            raise ValueError("Grid lengths and energy endpoints must be finite.")
        if min(self.lengths) <= 0 or not 0 < self.e_min < self.e_max:
            raise ValueError("Lengths and the increasing energy interval must be positive.")
        if self.spacing not in ("linear", "log"):
            raise ValueError("Energy spacing must be 'linear' or 'log'.")

    @property
    def xyz(self):
        return tuple(np.linspace(0, length, self.n + 2)[1:-1]
                     for length in self.lengths)

    @property
    def nodes(self):
        function = np.geomspace if self.spacing == "log" else np.linspace
        return function(self.e_min, self.e_max, self.m + 1)

    @property
    def energy(self):
        return self.nodes[:-1]

    @property
    def shape(self):
        return (self.n, self.n, self.n, self.m)

    @property
    def energy_weights(self):
        h = np.diff(self.nodes)
        return np.r_[h[0] / 2, (h[:-1] + h[1:]) / 2]

    @property
    def volume_element(self):
        return np.prod(np.asarray(self.lengths) / (self.n + 1))


def spectrum(energy, grid, alpha=3.0):
    """Smooth cutoff: the first three derivatives vanish at E_max."""
    return energy ** (-alpha) * np.maximum(1 - energy / grid.e_max, 0) ** 4


def modes(case):
    if case == "single":
        return [(1.0, (1, 1, 1), 3.0)]
    if case != "multimode":
        raise ValueError("Unknown modal benchmark case.")
    return [(1.0, (1, 1, 1), 3.0),
            (0.02, (2, 1, 2), 2.5),
            (0.015, (1, 3, 2), 2.0)]


def terms(grid, model, case, time=0.0, source=False):
    """Separated source-free modal solutions, or localized initial data."""
    if case not in ("single", "multimode", "localized"):
        raise ValueError("Unknown benchmark case.")
    if not np.isfinite(time) or time < 0:
        raise ValueError("Reference time must be finite and nonnegative.")
    if case == "multimode" and grid.n < 3:
        raise ValueError("The three-mode benchmarks require at least three spatial points.")
    if source:
        return []
    if case == "localized":
        if time != 0:
            raise ValueError("The localized case has no analytical time reference.")
        factors = [np.sin(np.pi * x / length)
                   * np.exp(-((x / length - center) / 0.18) ** 2)
                   for x, length, center in zip(grid.xyz, grid.lengths, (0.4, 0.5, 0.6))]
        return [factors + [spectrum(grid.energy, grid)]]

    result = []
    for amplitude, mode, alpha in modes(case):
        spatial = [np.sin(k * np.pi * x / length)
                   for k, x, length in zip(mode, grid.xyz, grid.lengths)]
        eigenvalue = sum((k * np.pi / length) ** 2
                         for k, length in zip(mode, grid.lengths))
        energy = grid.energy
        if model.cooling == 0:
            value = spectrum(energy, grid, alpha) * np.exp(
                -eigenvalue * model.diffusion(energy) * time)
        else:
            # Mask first, so a backward trajectory never divides by zero.
            front = grid.e_max / (1 + model.cooling * grid.e_max * time)
            valid = energy <= front
            value = np.zeros_like(energy)
            e = energy[valid]
            departure = e / (1 - model.cooling * e * time)
            exponent = model.delta - 1
            # log1p retains diffusion decay even when cooling is almost zero.
            log_ratio = -np.log1p(-model.cooling * e * time)
            if abs(exponent) < 1e-12:
                integral = log_ratio
            else:
                integral = e ** exponent * np.expm1(exponent * log_ratio) / exponent
            accumulated = model.d0 / model.e_ref ** model.delta * (integral / model.cooling)
            value[valid] = (spectrum(departure, grid, alpha) * (departure / e) ** 2
                            * np.exp(-eigenvalue * accumulated))
        result.append(spatial + [amplitude * value])
    return result


def dense_sum(separated, shape):
    result = np.zeros(shape)
    for factors in separated:
        term = factors[0]
        for factor in factors[1:]:
            term = np.multiply.outer(term, factor)
        result += term
    return result


def exact(grid, model, case, time):
    if case == "localized" and time > 0:
        from .reference import localized_reference
        return localized_reference(grid, model, time)
    return dense_sum(terms(grid, model, case, time), grid.shape)


def weighted_norm(array, grid):
    return np.sqrt(grid.volume_element * np.sum(array ** 2 * grid.energy_weights))


def relative_error(value, reference, grid):
    value, reference = np.asarray(value), np.asarray(reference)
    if value.shape != grid.shape or reference.shape != grid.shape:
        raise ValueError("Error arrays must match the grid shape.")
    if not np.isfinite(value).all() or not np.isfinite(reference).all():
        raise ValueError("Error arrays must contain only finite values.")
    denominator = weighted_norm(reference, grid)
    if denominator == 0:
        raise ValueError("Relative error is undefined for a zero reference.")
    error = float(weighted_norm(value - reference, grid) / denominator)
    if not np.isfinite(error):
        raise ValueError("The relative error is not finite.")
    return error
