"""Continuous finite-box reference for the source-free localized initial state.

The exact eigenfunction series is evaluated with finitely many modes and
Gauss-Legendre quadrature for its coefficients. Neither solver's discrete
operators nor its time steps are used here.
"""
import numpy as np
from scipy.integrate import quad
from scipy.special import roots_legendre

CENTERS = (0.4, 0.5, 0.6)
WIDTH = 0.18


def heat_factor(x, length, center, diffusion_time, modes=64, quadrature=256):
    nodes, weights = roots_legendre(quadrature)
    xi, weights = (nodes + 1) / 2, weights / 2
    k = np.arange(1, modes + 1)
    initial = np.sin(np.pi * xi) * np.exp(-((xi - center) / WIDTH) ** 2)
    coefficients = 2 * (np.sin(np.pi * k[:, None] * xi) @ (weights * initial))
    basis = np.sin(np.pi * x[:, None] / length * k)
    decay = np.exp(-(np.pi * k[:, None] / length) ** 2 * diffusion_time)
    return (basis * coefficients) @ decay


def localized_reference(grid, model, time=.2, modes=64, quadrature=256):
    if time < 0:
        raise ValueError('Time must be nonnegative.')
    energy = grid.energy
    valid = energy <= grid.e_max / (1 + model.cooling * grid.e_max * time)
    e = energy[valid]
    departure = e / (1 - model.cooling * e * time)
    # Integrate D along backward characteristics, independently of the closed
    # antiderivative in the existing modal reference.
    diffusion_time = np.array([
        quad(lambda age: float(model.diffusion(value / (1 - model.cooling * value * age))),
             0, time, epsabs=1e-14, epsrel=1e-12)[0] for value in e])
    profile = departure ** -3 * np.maximum(1 - departure / grid.e_max, 0) ** 4
    profile *= (departure / e) ** 2
    factors = [heat_factor(x, length, center, diffusion_time, modes, quadrature)
               for x, length, center in zip(grid.xyz, grid.lengths, CENTERS)]
    result = np.zeros(grid.shape)
    result[..., valid] = np.einsum('iq,jq,kq,q->ijkq', *factors, profile)
    return result
