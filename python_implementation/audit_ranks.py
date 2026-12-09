"""Independent rank audit in the discrete sine eigenbasis; no DMRG solves.

Modal benchmarks use their exact invariant subspaces. Localized benchmarks
use a truncated discrete sine expansion, checked against a larger expansion.
All norm checks here are unweighted Euclidean/Frobenius checks, matching TT
rounding, rather than the report's physical weighted solution-error metric.
"""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS'):
    os.environ[name] = '1'

import json
import argparse
from pathlib import Path
import numpy as np
import torch
from cosmic_rays import tensor_train as tt, qtt
from cosmic_rays.model import Grid, Model, terms, modes, spectrum
from cosmic_rays.operators import cooling_coefficients, cool_numpy

OUT = Path(__file__).resolve().parent / 'rank_audit'


def factorize(array, tolerance=1e-14):
    """TT-SVD of a small modal coefficient tensor."""
    shape = array.shape
    cores, left = [], 1
    work = tt.tensor(array)
    for size in shape[:-1]:
        u, s, vh = torch.linalg.svd(work.reshape(left * size, -1), full_matrices=False)
        rank = tt.retained_rank(s, tolerance / np.sqrt(3), len(s))
        cores.append(u[:, :rank].reshape(left, size, rank))
        work = s[:rank, None] * vh[:rank]
        left = rank
    cores.append(work.reshape(left, shape[-1], 1))
    return cores


def reference(grid, model, case, count=24):
    """Solve the discrete Strang/CN equations by scalar spatial eigenmodes."""
    c, u = cooling_coefficients(grid, model, .01)
    if case != 'localized':
        separated = []
        for amplitude, mode, alpha in modes(case):
            lam = sum(4 * (grid.n + 1)**2 * np.sin(k*np.pi/(2*(grid.n+1)))**2
                      for k in mode)
            rho = (1 - .0025*lam*model.diffusion(grid.energy)) / (
                   1 + .0025*lam*model.diffusion(grid.energy))
            energy = spectrum(grid.energy, grid, alpha)
            for _ in range(20):
                energy = energy * rho
                if model.cooling:
                    energy = cool_numpy(energy, c, u)
                energy = energy * rho
            spatial = [np.sin(k*np.pi*x) for k,x in zip(mode,grid.xyz)]
            separated.append(spatial + [amplitude*energy])
        return tt.from_terms(separated, 1e-14, 128)
    k = np.arange(1, min(count, grid.n)+1)
    basis = np.sqrt(2/(grid.n+1))*np.sin(np.pi*np.arange(1,grid.n+1)[:,None]*k/(grid.n+1))
    coefs = [basis.T @ f for f in terms(grid,model,case)[0][:3]]
    lam = 4*(grid.n+1)**2*np.sin(k*np.pi/(2*(grid.n+1)))**2
    total = lam[:,None,None]+lam[None,:,None]+lam[None,None,:]
    a = .0025 * total[...,None] * model.diffusion(grid.energy)
    rho = (1-a)/(1+a)
    values = np.einsum('i,j,k,q->ijkq',*coefs,spectrum(grid.energy,grid))
    for _ in range(20):
        values *= rho
        if model.cooling:
            values = cool_numpy(values,c,u)
        values *= rho
    cores = factorize(values)
    for j in range(3):
        cores[j] = torch.einsum('ik,akb->aib',tt.tensor(basis),cores[j])
    return cores


def relative_difference(a,b):
    return tt.norm(tt.add(a,tt.scale(b,-1))) / tt.norm(b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sizes', nargs='+', type=int, default=[4,8,16,32,64,128])
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    OUT.mkdir(exist_ok=True)
    recorded = json.loads((OUT.parent/'results_current/results.json').read_text())['samples']
    saved = OUT/'ranks.json'
    rows = json.loads(saved.read_text()) if args.resume and saved.exists() else []
    completed = {(r['n'],r['case'],r['model']) for r in rows}
    for n in args.sizes:
        grid = Grid(n=n,m=4*n)
        for case in ('single','multimode','localized'):
            for number in (1,2,3):
                if (n,case,number) in completed:
                    continue
                model = Model(number)
                cores = reference(grid,model,case,count=32)
                check = 0.
                if case == 'localized' and n > 32:
                    larger = reference(grid,model,case,count=40)
                    check = relative_difference(cores,larger)
                    cores = larger
                row = dict(n=n,case=case,model=number,
                           modal_expansion_check=check, ordinary={}, quantized={})
                for tol in (1e-9,1e-11,1e-13):
                    rounded = tt.rounded(cores,tol,256)
                    row['ordinary'][str(tol)] = dict(ranks=tt.ranks(rounded)[1:-1],
                        relative_change=relative_difference(rounded,cores))
                binary = qtt.vector(cores,1e-14,256)
                for tol in (1e-9,1e-11,1e-13):
                    rounded = tt.rounded(binary,tol,256)
                    row['quantized'][str(tol)] = dict(ranks=tt.ranks(rounded)[1:-1],
                        maximum=max(tt.ranks(rounded)),
                        relative_change=relative_difference(rounded,binary))
                row['recorded'] = {r['method']:r['ranks'][1:-1] for r in recorded
                    if (r['n'],r['case'],r['model'])==(n,case,number) and r['method']!='full'}
                if case == 'localized':
                    from cosmic_rays.solvers import evolve
                    solver = evolve(grid,model,case,backend='tt',reconstruct=False)
                    row['solver_vs_independent'] = relative_difference(solver.state,cores)
                    row['solver_rerounded_1e9'] = tt.ranks(tt.rounded(solver.state,1e-9,256))[1:-1]
                rows.append(row)
                (OUT/'ranks.json').write_text(json.dumps(rows,indent=2))
                print(n,case,number,'TT',row['ordinary']['1e-13']['ranks'],
                      'QTT',row['quantized']['1e-13']['maximum'],
                      'expansion check',f'{check:.2e}',flush=True)


if __name__=='__main__':
    main()
