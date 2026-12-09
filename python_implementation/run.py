"""Reproduce matched full, TT, MPO and QTT experiments: python run.py.

Each measurement runs in a fresh process with one CPU thread. Only the final
solution error is reported; algebraic residuals remain internal solver checks.
"""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[name] = '1'

import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import sys

import numpy as np
import torch
from scipy.integrate import quad
from cosmic_rays import qtt, tensor_train as tt
from cosmic_rays.model import Grid, Model, exact, relative_error, spectrum, terms
from cosmic_rays.reference import CENTERS, heat_factor
from cosmic_rays.solvers import evolve

ROOT = Path(__file__).resolve().parent


def physical_cores(cores, shape):
    """Merge QTT bits back into four physical TT cores without a dense array."""
    if len(cores) == len(shape):
        return cores
    result, start = [], 0
    for size in shape:
        stop = start + qtt.bits(size)
        core = cores[start]
        for next_core in cores[start + 1:stop]:
            core = torch.tensordot(core, next_core, dims=([-1], [0]))
        result.append(core.reshape(core.shape[0], size, core.shape[-1]))
        start = stop
    return result


def localized_error(cores, grid, model, time=.2, modes=64, quadrature=256):
    """Weighted relative L2 error, accumulated one 3D energy slice at a time."""
    factors = [core.numpy() for core in physical_cores(cores, grid.shape)]
    energy = grid.energy
    valid = energy <= grid.e_max / (1 + model.cooling * grid.e_max * time)
    e = energy[valid]
    departure = e / (1 - model.cooling * e * time)
    diffusion_time = np.array([
        quad(lambda age: float(model.diffusion(value / (1 - model.cooling * value * age))),
             0, time, epsabs=1e-14, epsrel=1e-12)[0] for value in e])
    heat = [heat_factor(x, length, center, diffusion_time, modes, quadrature)
            for x, length, center in zip(grid.xyz, grid.lengths, CENTERS)]
    energy_profile = spectrum(departure, grid) * (departure / e) ** 2
    numerator = denominator = 0.0
    xy = np.einsum('ia,ajb->ijb', factors[0][0], factors[1])
    for q, weight in enumerate(grid.energy_weights):
        z = factors[2] @ factors[3][:, q, 0]
        difference = np.einsum('ijb,bk->ijk', xy, z)
        if valid[q]:
            reference = np.einsum('i,j,k->ijk', heat[0][:, q], heat[1][:, q],
                                  heat[2][:, q]) * energy_profile[q]
            denominator += weight * np.sum(reference ** 2)
            difference -= reference
        numerator += weight * np.sum(difference ** 2)
    return float(np.sqrt(numerator / denominator))


def worker(job, output):
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    grid = Grid(n=job['n'], m=job['m'], spacing='log')
    model = Model(job['model'])
    reconstruct = job['method'] == 'full'
    result = evolve(grid, model, job['case'], final_time=.2, steps=20,
                    backend=job['method'], tolerance=1e-9, max_rank=64,
                    reconstruct=reconstruct)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if reconstruct:
        error = relative_error(result.values, exact(grid, model, job['case'], .2), grid)
    elif job['case'] == 'localized':
        error = localized_error(result.state, grid, model)
    else:
        # Subtract the trains before computing the norm to avoid cancellation.
        physical = physical_cores(result.state, grid.shape)
        reference = tt.from_terms(terms(grid, model, job['case'], .2), 1e-13, 64)
        difference = tt.add(physical, tt.scale(reference, -1))
        def weighted_norm(cores):
            weighted = [g.clone() for g in cores]
            weighted[-1] *= tt.tensor(np.sqrt(grid.energy_weights))[None, :, None]
            return tt.norm(weighted)
        error = weighted_norm(difference) / weighted_norm(reference)
    row = dict(**job, error=error,
               runtime_s=result.setup_seconds + result.evolution_seconds,
               storage_bytes=result.state_bytes,
               peak_bytes=peak if sys.platform == 'darwin' else peak * 1024,
               ranks=result.history[-1].get('ranks', []))
    if job['method'] != 'full':
        assert max(h['residual'] for h in result.history) <= 1e-9
    # Save one finest-grid evolution per model for physical slices.
    if job['method'] == 'tt' and job['case'] == 'localized' and job['n'] == 32:
        np.save(output / f"localized_model{job['model']}.npy", tt.full(result.state).numpy())
    (output / 'worker.json').write_text(json.dumps(row))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'results_current')
    parser.add_argument('--worker', type=Path)
    parser.add_argument('--repeats', type=int, default=1)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.worker:
        worker(json.loads(args.worker.read_text()), args.output)
        return
    metadata = dict(final_time=.2, steps=20, dt=.01, spacing='log',
                    levels=[(4,16),(8,32),(16,64),(32,128),(64,256),(128,512)],
                    fine_cases=['single','multimode','localized'], repeats=args.repeats,
                    models=[asdict(Model(i)) for i in (1,2,3)], Q=0,
                    tolerance=1e-9, truncation_tolerance=1e-13, rank_cap=64,
                    mpo_quantization_tolerance=1e-13, max_sweeps=12,
                    local_dense_limit=512, local_cg_maxiter=1000,
                    localized_centers=[.4,.5,.6], localized_width=.18,
                    reference_modes=64, reference_quadrature=256,
                    grid=asdict(Grid()), threads=1, dtype='float64',
                    python=platform.python_version(), torch=torch.__version__,
                    platform=platform.platform(),
                    timing='setup + evolution; excludes imports, reconstruction, reference, plotting',
                    memory=('peak process RSS after evolution, before any dense reconstruction '
                            'or analytical reference; includes imports and solver workspace'),
                    full_limit='Full-grid runs stop at n=16 to limit cached sparse-LU storage.',
                    fine_diagnostics='For n > 32, errors are accumulated by energy slice without dense reconstruction.',
                    source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in (ROOT/'cosmic_rays').glob('*.py')})
    existing = args.output / 'results.json'
    samples = json.loads(existing.read_text())['samples'] if existing.exists() else []
    completed_keys = {(r['n'], r['m'], r['case'], r['model'], r['method'], r['repeat'])
                      for r in samples}
    # Small matched tests first; larger compressed-only runs follow.
    for n,m in metadata['levels']:
        cases = ('single','multimode','localized')
        for case in cases:
            for model in (1,2,3):
                methods = ['full','tt','mpo','qtt'] if n <= 16 else ['tt','mpo','qtt']
                for repeat in range(args.repeats):
                    for method in methods if repeat % 2 == 0 else methods[::-1]:
                        job = dict(n=n,m=m,case=case,model=model,method=method,repeat=repeat)
                        key = (n,m,case,model,method,repeat)
                        if key in completed_keys:
                            continue
                        job_path = args.output / 'job.json'
                        job_path.write_text(json.dumps(job))
                        completed = subprocess.run([sys.executable,'-B',__file__,'--worker',str(job_path),
                                                    '--output',str(args.output)], capture_output=True,text=True)
                        if completed.returncode:
                            raise RuntimeError(f'{job}\n{completed.stderr}')
                        row = json.loads((args.output/'worker.json').read_text())
                        samples.append(row)
                        completed_keys.add(key)
                        (args.output/'results.json').write_text(json.dumps(
                            dict(metadata=metadata,samples=samples),indent=2))
                        print(f"{n:2} {case:9} M{model} {method:4}: {row['runtime_s']:.3f}s, "
                              f"error {row['error']:.4e}, rank {max(row['ranks'],default=0)}",flush=True)
    (args.output/'results.json').write_text(json.dumps(
        dict(metadata=metadata, samples=samples), indent=2))
    print('All experiments completed.',flush=True)


if __name__ == '__main__':
    main()
