"""Weighted Brownian tracers for the same continuum PDE as the TT solver.

These are an independent Monte Carlo illustration, not trajectories recovered
from TT snapshots. Initial samples come from the initial TT density. The exact
cooling law and integrated diffusion variance are used on each small step.
"""

import numpy as np


def increment(model, energy, dt):
    """Return integral D(E(s)) ds and the cooled energy over a step.

    The lab uses delta=1/2 in Models II/III. For quadratic cooling this
    integral is 2*D(E)*dt/(sqrt(1+b0*E*dt)+1), avoiding cancellation.
    """
    if model.cooling and model.delta != .5:
        raise ValueError("The tracer cooling integral currently requires delta=1/2.")
    ratio = 1 + model.cooling * energy * dt
    diffusion_time = model.diffusion(energy) * dt
    if model.cooling:
        diffusion_time *= 2 / (np.sqrt(ratio) + 1)
    return diffusion_time, energy / ratio


def simulate(initial, band_mass, model, times, substep=.0025, seed=20261210):
    """Simulate absorbing-box paths at specified output times.

    Brownian-bridge tests catch crossings between two interior endpoints.
    Separate-face bridge probabilities are sufficient at these small steps;
    crossing opposite faces within one step is exponentially negligible.
    Trajectories are retained by identity and never respawned after escape.
    Cooling continues below the TT grid's lower energy limit. Only spatial
    boundary crossings remove a tracer; comparison with TT filters energy.
    """
    initial = np.asarray(initial)
    count = initial.shape[0] * initial.shape[1]
    positions = initial[..., :3].reshape(count, 3).copy()
    energy = initial[..., 3].reshape(count).copy()
    weights = np.repeat(np.asarray(band_mass) / initial.shape[1], initial.shape[1])
    death = np.full(count, times[-1] + 1.)
    alive = np.ones(count, dtype=bool)
    frames = np.empty((len(times), count, 4), dtype=np.float32)
    frames[0] = np.column_stack((positions, energy))
    rng = np.random.default_rng(seed)
    current = 0.
    for frame, target in enumerate(times[1:], start=1):
        steps = max(1, round((target - current) / substep))
        dt = (target - current) / steps
        for _ in range(steps):
            diffusion_time, cooled = increment(model, energy, dt)
            proposed = positions + rng.normal(size=positions.shape) * np.sqrt(2 * diffusion_time[:, None])
            inside = ((proposed > 0) & (proposed < 1)).all(axis=1)
            denominator = np.maximum(diffusion_time[:, None], np.finfo(float).tiny)
            lower = np.exp(-np.maximum(positions * proposed, 0) / denominator)
            upper = np.exp(-np.maximum((1 - positions) * (1 - proposed), 0) / denominator)
            uniforms = rng.random((count, 3, 2))
            crossed = ((uniforms[:, :, 0] < lower) | (uniforms[:, :, 1] < upper)).any(axis=1)
            lost = alive & (~inside | crossed)
            death[lost] = current + dt
            positions[alive] = np.clip(proposed[alive], 0, 1)
            alive[lost] = False
            energy = cooled
            current += dt
        current = float(target)
        frames[frame] = np.column_stack((positions, energy))
    return frames, death, weights


def mass_statistics(death, weights, times, energy=None, energy_range=(1., 10.)):
    """Weighted mass and stratified sampling error for spatial survivors.

    Supply energy[time,particle] to count only survivors in energy_range,
    for comparison with the finite TT grid. Without it, all energies count.
    """
    survived = np.asarray(times)[:, None] <= death[None, :]
    if energy is not None:
        energy = np.asarray(energy)
        if energy.shape != survived.shape or not np.isfinite(energy).all():
            raise ValueError("Energy samples must be finite and match time/particle dimensions.")
        survived &= (energy >= energy_range[0]) & (energy <= energy_range[1])
    mass = survived @ weights
    per_band = len(weights) // 3
    variance = np.zeros(len(times))
    for band in range(3):
        sample = survived[:, band * per_band:(band + 1) * per_band].astype(float)
        variance += (per_band * weights[band * per_band]) ** 2 * sample.var(axis=1, ddof=1) / per_band
    return mass, np.sqrt(variance)
