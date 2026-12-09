"""Representation checks against independent full-grid evolution."""
import unittest
import numpy as np
import torch
from cosmic_rays import mpo, qtt, tensor_train as tt
from cosmic_rays.model import Grid, Model, exact, relative_error
from cosmic_rays.solvers import evolve, TTStepper


class FormatTests(unittest.TestCase):
    def test_mpo_and_qtt_operator_actions(self):
        g, model, dt = Grid(n=4,m=8), Model(3), .01
        rng = np.random.default_rng(41)
        x = tt.from_terms([[rng.normal(size=n) for n in g.shape] for _ in range(2)])
        a = mpo.diffusion_operator(g,model,-dt/4)
        expected = tt.full(tt.apply(TTStepper(g,model,dt,1e-9,24).a,x))
        np.testing.assert_allclose(tt.full(mpo.apply(a,x)),expected,atol=1e-12)
        quantized = mpo.apply(qtt.operator(a),qtt.vector(x))
        np.testing.assert_allclose(tt.full(quantized).reshape(g.shape),expected,atol=1e-11)

    def test_mpo_matrix_free_local_solve(self):
        rng = np.random.default_rng(6)
        factors = []
        for n in (2, 9, 15, 2):
            a = rng.normal(size=(n,n))
            factors.append(tt.tensor(a @ a.T + n * np.eye(n)))
        dense = factors[0]
        for factor in factors[1:]:
            dense = torch.kron(dense, factor)
        truth = tt.tensor(rng.normal(size=(2,9,15,2)))
        rhs = (dense @ truth.reshape(-1)).reshape(truth.shape)
        left, first, second, right = factors
        computed = mpo.local_solve(left[:,None,:], first[None,:,:,None],
                                   second[None,:,:,None], right[:,None,:],
                                   rhs, torch.zeros_like(rhs), 1e-13)
        np.testing.assert_allclose(computed, truth, rtol=1e-10, atol=1e-11)

    def test_all_formats_against_full_evolution(self):
        torch.set_num_threads(1)
        g = Grid(n=4,m=8)
        for model in (Model(1),Model(2),Model(3)):
            for case in ('single','multimode','localized'):
                a = evolve(g,model,case,steps=3,final_time=.03)
                for method in ('tt','mpo','qtt'):
                    b = evolve(g,model,case,steps=3,final_time=.03,backend=method)
                    self.assertLess(relative_error(b.values,a.values,g),2e-8)

    def test_localized_reference_convergence(self):
        from cosmic_rays.reference import localized_reference
        g = Grid(n=8,m=32)
        for model in (Model(1),Model(2),Model(3)):
            a = localized_reference(g,model,.2,64,256)
            b = localized_reference(g,model,.2,96,512)
            self.assertLess(relative_error(a,b,g),1e-11)
            np.testing.assert_allclose(exact(g,model,'localized',.2),a)

    def test_qtt_rejects_nonbinary_grid(self):
        with self.assertRaises(ValueError):
            qtt.bits(10)
