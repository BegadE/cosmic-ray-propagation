"""Independent checks of cooling, diffusion variance and particle absorption."""

import unittest
import numpy as np
from scipy.integrate import quad

from cosmic_rays.model import Model
from cosmic_rays.tracers import increment, simulate, mass_statistics


class TracerTests(unittest.TestCase):
    def initial(self, count=100):
        values = np.full((3, count, 4), .5)
        values[:, :, 3] = np.array([1.5, 3., 6.])[:, None]
        return values

    def test_integrated_variance_against_independent_quadrature(self):
        model, energy, dt = Model(3), np.array([1., 3., 9.]), .13
        actual, cooled = increment(model, energy, dt)
        expected = [quad(lambda s: float(model.diffusion(e / (1 + model.cooling * e * s))), 0, dt)[0]
                    for e in energy]
        np.testing.assert_allclose(actual, expected, rtol=1e-13)
        np.testing.assert_allclose(cooled, energy / (1 + .1 * energy * dt), rtol=1e-14)

    def test_brownian_variance_and_no_energy_loss_without_cooling(self):
        initial = self.initial(3000)
        frames, death, weights = simulate(initial, np.array([.8, .15, .05]), Model(1), [0, .01])
        displacement = frames[-1, :, :3] - .5
        np.testing.assert_allclose(displacement.var(axis=0), np.full(3, 2 * .01 * .01), rtol=.05)
        np.testing.assert_array_equal(frames[0, :, 3], frames[-1, :, 3])
        self.assertTrue(np.all(death > .01))
        mass, error = mass_statistics(death, weights, [0, .01])
        np.testing.assert_allclose(mass, [1, 1]); np.testing.assert_array_equal(error, 0)

    def test_identity_absorption_and_cooling(self):
        initial, times = self.initial(), np.linspace(0, 5, 26)
        frames, death, weights = simulate(initial, np.array([.8, .15, .05]), Model(3), times)
        expected = frames[0, :, 3][None, :] / (1 + .1 * times[:, None] * frames[0, :, 3][None, :])
        np.testing.assert_allclose(frames[:, :, 3], expected, rtol=1e-6)
        for p in np.flatnonzero(death <= 5):
            after = frames[times >= death[p], p, :3]
            if len(after) > 1:
                np.testing.assert_array_equal(after[1:], np.repeat(after[:1], len(after) - 1, axis=0))
        mass, _ = mass_statistics(death, weights, times)
        self.assertTrue(np.all(np.diff(mass) <= 1e-15))
        self.assertLess(mass[-1], mass[0])

    def test_exit_endpoint_is_included(self):
        mass, _ = mass_statistics(np.array([0., 1., 2., 2., 2., 2.]),
                                  np.full(6, 1 / 6), [0, .01])
        np.testing.assert_allclose(mass, [1., 5 / 6])

    def test_particles_move_below_tt_range_and_comparison_excludes_them(self):
        initial, times = self.initial(20), np.array([0., 1., 2., 5.])
        paths, death, weights = simulate(initial, np.array([.8, .15, .05]),
                                          Model(3, d0=1e-6), times)
        # Tiny diffusion keeps these centered particles away from spatial faces.
        self.assertTrue(np.all(death > times[-1]))
        self.assertTrue(np.all(paths[-1, :20, 3] < 1))
        self.assertTrue(np.all(paths[-1, :, 3] > 0))
        self.assertGreater(np.linalg.norm(paths[-1, :20, :3] - paths[-2, :20, :3]), 0)
        all_energy_mass, _ = mass_statistics(death, weights, times)
        tt_mass, _ = mass_statistics(death, weights, times, energy=paths[:, :, 3])
        np.testing.assert_allclose(all_energy_mass, 1.)
        self.assertAlmostEqual(tt_mass[-1], .2)
        self.assertEqual(tt_mass[0], all_energy_mass[0])


if __name__ == '__main__':
    unittest.main()
