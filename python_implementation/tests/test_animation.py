"""Check that animation fields and sampling correspond to the numerical density."""

import unittest

import numpy as np
import torch

from cosmic_rays import tensor_train as tt
from cosmic_rays.animation import inspect_snapshot, saved_state_error
from cosmic_rays.model import Grid, Model, exact, terms
from cosmic_rays.solvers import evolve

torch.set_num_threads(1)


class AnimationTests(unittest.TestCase):
    def test_snapshot_callback_observes_complete_steps(self):
        grid, snapshots = Grid(n=4, m=16), []
        def save(step, time, state):
            snapshots.append((step, time, [g.clone() for g in state]))
        run = evolve(grid, Model(3), "localized", steps=2, backend="mpo", on_snapshot=save)
        self.assertEqual([s[0] for s in snapshots], [0, 1, 2])
        np.testing.assert_allclose([s[1] for s in snapshots], [0, .1, .2])
        np.testing.assert_allclose(tt.full(snapshots[0][2]), exact(grid, Model(3), "localized", 0), atol=1e-15)
        independent = evolve(grid, Model(3), "localized", steps=1, final_time=.1, backend="full")
        np.testing.assert_allclose(tt.full(snapshots[1][2]), independent.values, atol=2e-12)
        np.testing.assert_array_equal(tt.full(snapshots[-1][2]), run.values)

    def test_fields_weights_and_samples_against_dense_density(self):
        grid = Grid(n=4, m=16)
        cores = tt.from_terms(terms(grid, Model(1), "localized"))
        field = inspect_snapshot(cores, grid, per_band=25)
        value = tt.full(cores).numpy()
        integrated = value.sum(axis=(0, 1, 2)) * grid.volume_element
        np.testing.assert_allclose(field["spectrum"], integrated, rtol=2e-14)
        self.assertAlmostEqual(field["mass"], float(integrated @ grid.energy_weights), places=15)
        self.assertAlmostEqual(field["mass"], float(field["band_mass"].sum()), places=15)
        for row, q in enumerate(field["heat_indices"]):
            np.testing.assert_allclose(field["heatmaps"][row], np.pad(value[:, :, field["z_index"], q], 1))
        np.testing.assert_array_equal(field["points"], inspect_snapshot(cores, grid, per_band=25)["points"])
        self.assertTrue(np.all((field["points"][..., :3] > 0) & (field["points"][..., :3] < 1)))
        self.assertLess(saved_state_error(cores, value, grid), 1e-14)

    def test_material_negativity_is_rejected(self):
        grid = Grid(n=4, m=16)
        positive = [np.ones(n) for n in grid.shape]
        oscillation = [np.array([-3., 1., 1., 1.])] + [np.ones(n) for n in grid.shape[1:]]
        with self.assertRaisesRegex(ValueError, "negative TT density"):
            inspect_snapshot(tt.from_terms([positive, oscillation]), grid, per_band=10)


if __name__ == "__main__":
    unittest.main()
