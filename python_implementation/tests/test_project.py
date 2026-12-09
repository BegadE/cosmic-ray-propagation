"""Mathematical checks, including independent references and failure paths."""

import unittest

import numpy as np
import torch

from cosmic_rays import tensor_train as tt
from cosmic_rays.convergence import semidiscrete_reference
from cosmic_rays.model import Grid, Model, exact, relative_error, terms, dense_sum
from cosmic_rays.operators import FullStepper, cool_numpy, cooling_coefficients, spatial_laplacian
from cosmic_rays.solvers import TTStepper, evolve

torch.set_num_threads(1)


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.grid = Grid(n=3, m=12)

    def test_initial_values_and_model_limits(self):
        g = self.grid
        for number in (1, 2, 3):
            np.testing.assert_allclose(exact(g, Model(number), "multimode", 0),
                                       exact(g, Model(1), "multimode", 0))
        np.testing.assert_allclose(exact(g, Model(1), "single", .2),
                                   exact(g, Model(2, delta=0), "single", .2))
        np.testing.assert_allclose(exact(g, Model(2), "single", .2),
                                   exact(g, Model(3, b0=0), "single", .2))

    def test_characteristic_support_and_log_branch(self):
        for delta in (.5, 1., 1. + 1e-8):
            value = exact(self.grid, Model(3, delta=delta), "single", 20)
            self.assertTrue(np.isfinite(value).all())
            np.testing.assert_array_equal(value, 0)
        a = exact(self.grid, Model(3, delta=1), "single", .2)
        b = exact(self.grid, Model(3, delta=1 + 1e-8), "single", .2)
        np.testing.assert_allclose(a, b, rtol=1e-7, atol=1e-12)

    def test_weak_cooling_has_diffusion_limit(self):
        for delta in (.5, 1., 1.5):
            diffusion = Model(2, delta=delta, e_ref=2.)
            weak_cooling = Model(3, delta=delta, b0=1e-20, e_ref=2.)
            np.testing.assert_allclose(exact(self.grid, weak_cooling, "single", .2),
                                       exact(self.grid, diffusion, "single", .2),
                                       rtol=2e-14, atol=1e-15)

    def test_cooling_particle_balance(self):
        for spacing in ("linear", "log"):
            g, model, dt = Grid(n=3, m=17, spacing=spacing), Model(3), .003
            before = np.random.default_rng(5).random((4, g.m))
            after = cool_numpy(before, *cooling_coefficients(g, model, dt))
            actual = (after - before) @ g.energy_weights
            expected = -dt * model.loss(g.e_min) * (before[:, 0] + after[:, 0]) / 2
            np.testing.assert_allclose(actual, expected, atol=2e-15)

    def test_spatial_boundary_stencil(self):
        g = self.grid
        phi = exact(g, Model(1), "single", 0)[..., 0].ravel()
        eigenvalue = sum(4 * (g.n + 1) ** 2 / length ** 2
                         * np.sin(np.pi / (2 * (g.n + 1))) ** 2 for length in g.lengths)
        np.testing.assert_allclose(spatial_laplacian(g) @ phi, -eigenvalue * phi, atol=1e-13)

    def test_full_vs_tt_all_models_and_cases(self):
        for model in (Model(1), Model(2), Model(3)):
            for case in ("single", "multimode", "localized"):
                with self.subTest(model=model.number, case=case):
                    a = evolve(self.grid, model, case, steps=3)
                    b = evolve(self.grid, model, case, steps=3, backend="tt")
                    self.assertLess(relative_error(b.values, a.values, self.grid), 1e-8)

    def test_temporal_second_order(self):
        g, model = self.grid, Model(3)
        reference = semidiscrete_reference(g, model, .2)
        errors = [relative_error(evolve(g, model, "single", steps=n).values, reference, g)
                  for n in (4, 8, 16)]
        for old, new in zip(errors, errors[1:]):
            self.assertGreater(old / new, 3.8)
            self.assertLess(old / new, 4.2)

    def test_random_step_against_dense_cn(self):
        # Independent dense oracle: nonmodal data, a rectangular box, linear
        # energy nodes, and a nonzero source exercise the general update.
        g = Grid(n=3, m=5, lengths=(1., 1.5, 2.), spacing="linear")
        model, dt = Model(3, e_ref=2.), .04
        rng = np.random.default_rng(6)
        initial_terms = [[rng.normal(size=n) for n in g.shape] for _ in range(3)]
        source_terms = [[rng.normal(size=n) for n in g.shape] for _ in range(2)]
        initial = dense_sum(initial_terms, g.shape)
        source = dense_sum(source_terms, g.shape)
        laplacian = np.zeros((g.n ** 3, g.n ** 3))
        for i, j, k in np.ndindex((g.n,) * 3):
            index = np.ravel_multi_index((i, j, k), (g.n,) * 3)
            for axis, length in enumerate(g.lengths):
                h = length / (g.n + 1)
                laplacian[index, index] -= 2 / h ** 2
                for direction in (-1, 1):
                    neighbor = [i, j, k]
                    neighbor[axis] += direction
                    if 0 <= neighbor[axis] < g.n:
                        column = np.ravel_multi_index(neighbor, (g.n,) * 3)
                        laplacian[index, column] += 1 / h ** 2
        diffusion = np.kron(laplacian, np.diag(model.diffusion(g.energy)))
        widths = np.diff(g.nodes)
        mass = np.diag(widths / 2) + np.diag(widths[:-1] / 2, 1)
        flux = -np.diag(model.loss(g.energy)) + np.diag(model.loss(g.energy[1:]), 1)
        cooling = np.kron(np.eye(g.n ** 3), np.linalg.solve(mass, flux))
        identity = np.eye(initial.size)
        reference = (initial + dt / 2 * source).ravel()
        for generator, duration in ((diffusion, dt / 2), (cooling, dt), (diffusion, dt / 2)):
            reference = np.linalg.solve(identity - duration / 2 * generator,
                                        (identity + duration / 2 * generator) @ reference)
        reference = reference.reshape(g.shape) + dt / 2 * source
        full = FullStepper(g, model, dt).step(initial, source, dt)
        compressed = TTStepper(g, model, dt, 1e-11, 24).step(
            tt.from_terms(initial_terms), tt.from_terms(source_terms), dt)
        np.testing.assert_allclose(full, reference, atol=2e-13)
        self.assertLess(relative_error(tt.full(compressed).numpy(), reference, g), 1e-10)

    def test_bad_parameters(self):
        with self.assertRaises(ValueError):
            Grid(e_min=0)
        with self.assertRaises(ValueError):
            Model(4)
        for options in ({"d0": np.nan}, {"delta": np.inf}, {"b0": np.nan}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                Model(**options)
        for options in ({"e_max": np.inf}, {"lengths": (1, np.nan, 1)}, {"n": 3.5}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                Grid(**options)
        for options in ({"final_time": np.nan}, {"steps": 2.5},
                        {"tolerance": np.nan}, {"max_rank": 2.5}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                evolve(self.grid, Model(), **options)
        with self.assertRaises(ValueError):
            terms(self.grid, Model(), "typo", source=True)
        with self.assertRaises(ValueError):
            exact(self.grid, Model(), "single", -1)
        with self.assertRaises(ValueError):
            exact(Grid(n=2), Model(), "multimode", 0)

    def test_invalid_error_arrays_are_rejected(self):
        reference = exact(self.grid, Model(), "single", 0)
        for value in (np.full(self.grid.shape, np.nan),
                      np.full(self.grid.shape, np.inf), np.ones(self.grid.m)):
            with self.assertRaises(ValueError):
                relative_error(value, reference, self.grid)
        with self.assertRaises(ValueError):
            relative_error(reference, np.zeros(self.grid.shape), self.grid)


class TensorTests(unittest.TestCase):
    def test_algebra_against_dense_arrays(self):
        rng = np.random.default_rng(4)
        separated = [[rng.normal(size=n) for n in (3, 4, 5, 6)] for _ in range(3)]
        train = tt.from_terms(separated)
        reference = dense_sum(separated, (3, 4, 5, 6))
        np.testing.assert_allclose(tt.full(train).numpy(), reference, atol=2e-13)
        self.assertAlmostEqual(tt.norm(train), np.linalg.norm(reference), places=11)

    def test_dmrg_adapts_rank_from_one(self):
        grid, model = Grid(n=4, m=10), Model(3)
        stepper = TTStepper(grid, model, .02, 1e-10, 12)
        target = tt.from_terms(terms(grid, model, "multimode"))
        rhs = tt.apply(stepper.a, target)
        initial = [torch.ones((1, n, 1), dtype=tt.DTYPE) for n in grid.shape]
        result, history = tt.dmrg_solve(stepper.a, rhs, initial, tolerance=1e-10)
        self.assertLess(history[-1], 1e-10)
        self.assertGreater(max(tt.ranks(result)), 1)
        np.testing.assert_allclose(tt.full(result), tt.full(target), atol=1e-10)

    def test_rank_cap_failure_is_explicit(self):
        grid, model = Grid(n=4, m=10), Model(3)
        stepper = TTStepper(grid, model, .02, 1e-10, 1)
        target = tt.from_terms(terms(grid, model, "multimode"))
        initial = [torch.ones((1, n, 1), dtype=tt.DTYPE) for n in grid.shape]
        with self.assertRaises(RuntimeError):
            tt.dmrg_solve(stepper.a, tt.apply(stepper.a, target), initial,
                          tolerance=1e-10, max_rank=1, max_sweeps=2)

    def test_initial_compression_rejects_insufficient_rank(self):
        with self.assertRaisesRegex(RuntimeError, "TT rounding needs rank"):
            evolve(Grid(n=4, m=10), Model(3), backend="tt", max_rank=1, steps=1)

    def test_cooling_only_changes_energy_core(self):
        g, model = Grid(n=4, m=12), Model(3)
        train = tt.from_terms(terms(g, model, "multimode"))
        stepper = TTStepper(g, model, .01, 1e-9, 24)
        cooled = stepper.cool(train)
        expected = cool_numpy(tt.full(train).numpy(), *cooling_coefficients(g, model, .01))
        np.testing.assert_allclose(tt.full(cooled), expected, atol=1e-13)
        self.assertEqual(tt.ranks(train), tt.ranks(cooled))
        for old, new in zip(train[:-1], cooled[:-1]):
            self.assertTrue(torch.equal(old, new))

    def test_matrix_free_local_solve(self):
        rng = np.random.default_rng(1)
        shapes = (2, 9, 15, 2)  # 540 unknowns selects the iterative local solve.
        factors = []
        for n in shapes:
            a = rng.normal(size=(n, n))
            factors.append(tt.tensor(a @ a.T + n * np.eye(n)))
        exact_pair = tt.tensor(rng.normal(size=shapes))
        matrix = torch.einsum("ab,ij,kl,cd->aikcbjld", *factors).reshape(540, 540)
        rhs = (matrix @ exact_pair.reshape(-1)).reshape(shapes)
        result = tt.local_solve([factors], rhs, torch.zeros_like(rhs), 1e-12)
        self.assertLess(float(torch.linalg.vector_norm(result - exact_pair)
                              / torch.linalg.vector_norm(exact_pair)), 1e-10)


if __name__ == "__main__":
    unittest.main()
