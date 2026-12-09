"""Read physical fields and weighted density markers directly from four TT cores.

Only one spatial cube is formed at a time, never the full space-energy array.
Markers are sampled density glyphs, not individual particle trajectories.
"""

import numpy as np


BANDS = ((1.0, 2.0), (2.0, 4.0), (4.0, 10.0))


def cube_at_energy(cores, q):
    a, b, c, d = [core.detach().cpu().numpy() for core in cores]
    xy = np.einsum("ia,ajb->ijb", a[0], b)
    return np.einsum("ijb,bk->ijk", xy, c @ d[:, q, 0], optimize=True)


def inspect_snapshot(cores, grid, per_band=600, seed=20261209):
    """Contract heatmaps/spectra and sample the joint space-energy distribution.

    Each energy band gets the same number of markers for visibility. Their
    statistical weights are band_mass/per_band; they are not equal-weight
    particles across bands. Random variates are reused between models and
    frames. These density samples have no trajectory identities; the moving
    lab particles are integrated separately in tracers.py.
    """
    if len(cores) != 4 or per_band < 0:
        raise ValueError("Use four physical TT cores and a nonnegative marker count.")
    arrays = [g.detach().cpu().numpy() for g in cores]
    a, b, c, d = arrays
    xy = np.einsum("ia,ajb->ijb", a[0], b)
    xyz_sum = a.sum(axis=1) @ b.sum(axis=1) @ c.sum(axis=1)
    integrated = (xyz_sum @ d[:, :, 0]).ravel() * grid.volume_element
    if not np.isfinite(integrated).all():
        raise ValueError("The TT spectrum contains nonfinite values.")
    energy_mass = integrated * grid.energy_weights
    band_masks = [(grid.energy >= lo) & (grid.energy < hi)
                  for lo, hi in BANDS]
    band_masks[-1] |= grid.energy == BANDS[-1][1]
    band_mass = np.array([energy_mass[mask].sum() for mask in band_masks])
    rng = np.random.default_rng(seed)
    u_energy = rng.random((3, per_band))
    u_space = rng.random((3, per_band))
    jitter = rng.uniform(-.45, .45, (3, per_band, 3))
    chosen = np.zeros((3, per_band), dtype=int)
    for band, mask in enumerate(band_masks):
        if per_band == 0:
            continue
        qs = np.flatnonzero(mask)
        probabilities = np.maximum(energy_mass[mask], 0)
        if len(qs) == 0 or probabilities.sum() <= 0:
            raise ValueError("Each displayed energy band needs positive mass.")
        cdf = np.cumsum(probabilities) / probabilities.sum()
        chosen[band] = qs[np.searchsorted(cdf, u_energy[band], side="right")]

    iz = int(np.argmin(abs(grid.xyz[2] - .6)))
    heat_indices = [int(np.argmin(abs(grid.energy - e))) for e in (2., 5.)]
    heatmaps = np.empty((2, grid.n + 2, grid.n + 2))
    points = np.empty((3, per_band, 4))
    total_mass = float(energy_mass.sum())
    negative_mass, negative_count, minimum, maximum = 0., 0, np.inf, 0.
    for q, weight in enumerate(grid.energy_weights):
        cube = np.einsum("ijb,bk->ijk", xy, c @ d[:, q, 0], optimize=True)
        if not np.isfinite(cube).all():
            raise ValueError("The TT density contains nonfinite values.")
        minimum, maximum = min(minimum, cube.min()), max(maximum, cube.max())
        negative_count += int(np.count_nonzero(cube < 0))
        negative_mass += float(-np.minimum(cube, 0).sum() * weight * grid.volume_element)
        if q in heat_indices:
            heatmaps[heat_indices.index(q)] = np.pad(cube[:, :, iz], 1)
        for band in range(3):
            select = np.flatnonzero(chosen[band] == q)
            if not len(select):
                continue
            positive = np.maximum(cube.ravel(), 0)
            cdf = np.cumsum(positive)
            if cdf[-1] <= 0:
                raise ValueError("Cannot sample a spatial slice with zero mass.")
            indices = np.searchsorted(cdf / cdf[-1], u_space[band, select], side="right")
            ijk = np.array(np.unravel_index(indices, cube.shape)).T
            h = np.asarray(grid.lengths) / (grid.n + 1)
            points[band, select, :3] = (ijk + 1 + jitter[band, select]) * h
            points[band, select, 3] = grid.energy[q]
    # Roundoff-scale clipping is permitted only in display sampling. Quantitative
    # fields, spectra and mass retain the raw TT values, and diagnostics are saved.
    negative_fraction = negative_mass / max(abs(total_mass), np.finfo(float).tiny)
    if minimum < -1e-8 * maximum or negative_fraction > 1e-8:
        raise ValueError("Material negative TT density: do not interpret it as probabilities.")
    return dict(heatmaps=heatmaps, spectrum=integrated, mass=total_mass,
                band_mass=band_mass, points=points,
                diagnostics=dict(minimum=float(minimum), maximum=float(maximum),
                                 negative_entries=negative_count,
                                 clipped_mass_fraction=negative_fraction),
                heat_indices=heat_indices, z_index=iz)


def saved_state_error(cores, reference, grid):
    """Weighted discrepancy against a saved final array, streamed by energy."""
    numerator = denominator = 0.
    for q, weight in enumerate(grid.energy_weights):
        expected = reference[..., q]
        numerator += weight * np.sum((cube_at_energy(cores, q) - expected) ** 2)
        denominator += weight * np.sum(expected ** 2)
    return float(np.sqrt(numerator / denominator))
