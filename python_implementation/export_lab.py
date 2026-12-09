"""Build extended-time TT fields and separate diffusion paths for the web lab.

The report experiments and original short movie data are left intact.
python -B export_lab.py   # n=32, m=128, T=5, dt=.01, all three cases
"""

import os
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[name] = "1"

import argparse
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache" / "matplotlib"))

import numpy as np
import torch
from matplotlib import colormaps

from cosmic_rays.animation import inspect_snapshot
from cosmic_rays.model import Grid, Model
from cosmic_rays.solvers import evolve
from cosmic_rays.tracers import simulate, mass_statistics

OUT = ROOT.parent / "output" / "animation"


def build(case, n=32, m=128, final_time=5., dt=.01, markers=400):
    grid = Grid(n=n, m=m)
    steps = round(final_time / dt)
    if not np.isclose(steps * dt, final_time) or steps % 10:
        raise ValueError("Use an interval with a whole number of 10-step blocks.")
    target = OUT / "lab_data" / case
    target.mkdir(parents=True, exist_ok=True)
    viewer_data = OUT / "viewer" / "cases"
    viewer_data.mkdir(parents=True, exist_ok=True)
    field_path = target / "fields.npz"
    if field_path.exists():
        saved = np.load(field_path)
        if saved["times"][-1] != final_time or saved["heatmaps"].shape[-1] != n + 2 or len(saved["energy"]) != m:
            raise ValueError("Existing lab cache uses different parameters; use a separate output directory.")
        arrays = dict(saved)
        records = json.loads((target / "validation.json").read_text())
    else:
        models, archive, records = [], {}, []
        initial = None
        for number in (1, 2, 3):
            frames, states, diagnostics = [], [], []
            def snapshot(step, time, cores):
                nonlocal initial
                if step % 10:
                    return
                frame = inspect_snapshot(cores, grid, per_band=0)
                frames.append(frame)
                states.append([g.clone() for g in cores])
                diagnostics.append(frame["diagnostics"])
                if step == 0 and number == 1:
                    initial = inspect_snapshot(cores, grid, per_band=markers)
                if step % 100 == 0:
                    print(f"{case} / Model {number}: t={time:.2f}", flush=True)
            result = evolve(grid, Model(number), case, final_time=final_time, steps=steps,
                            backend="mpo", reconstruct=False, on_snapshot=snapshot)
            residual = max(row["residual"] for row in result.history)
            mass = np.array([f["mass"] for f in frames])
            if residual > 1e-9 or np.any(np.diff(mass) > 1e-8 * mass[0]):
                raise RuntimeError("Extended TT run failed its residual or mass check.")
            records.append(dict(model=number, largest_residual=residual, diagnostics=diagnostics))
            models.append(frames)
            archive[f"model{number}"] = states
        arrays = {key: np.array([[f[key] for f in model] for model in models])
                  for key in ("heatmaps", "spectrum", "mass", "band_mass")}
        arrays.update(times=np.linspace(0, final_time, steps // 10 + 1), energy=grid.energy,
                      initial_points=initial["points"], initial_band_mass=initial["band_mass"])
        np.savez_compressed(field_path, **arrays)
        torch.save(archive, target / "tt_snapshots.pt")
        (target / "validation.json").write_text(json.dumps(records, indent=2))
    # Identity-preserving paths are sampled independently from the PDE's SDE.
    # A finer Brownian step handles absorption; exact integrated variance handles cooling.
    path_times = np.linspace(0, final_time, round(final_time / .02) + 1)
    all_paths, deaths, stats = [], [], []
    for number in (1, 2, 3):
        paths, death, weights = simulate(arrays["initial_points"], arrays["initial_band_mass"],
                                          Model(number), path_times)
        all_paths.append(paths)
        deaths.append(death)
        sampled = np.rint(arrays["times"] / .02).astype(int)
        mass, stderr = mass_statistics(death, weights, arrays["times"],
                                        energy=paths[sampled, :, 3],
                                        energy_range=(grid.e_min, grid.e_max))
        spatial_mass, _ = mass_statistics(death, weights, arrays["times"])
        discrepancy = abs(mass[-1] - arrays["mass"][number - 1, -1])
        allowance = 5 * stderr[-1] + .02 * arrays["mass"][number - 1, 0]
        if discrepancy > allowance:
            raise RuntimeError("Tracer mass disagrees with TT beyond sampling/discretization allowance.")
        stats.append(dict(model=number, tt_range_remaining_fraction=float(mass[-1] / mass[0]),
                          spatial_remaining_fraction=float(spatial_mass[-1] / mass[0]),
                          below_tt_remaining_fraction=float((spatial_mass[-1] - mass[-1]) / mass[0]),
                          tt_remaining_fraction=float(arrays["mass"][number - 1, -1] / mass[0]),
                          final_mass_difference=float(discrepancy / mass[0]),
                          sampling_standard_error=float(stderr[-1] / mass[0])))
    paths = np.asarray(all_paths, dtype="<f4")
    paths.tofile(viewer_data / f"{case}-paths.bin")
    np.savez_compressed(target / "tracers.npz", paths=paths, death_times=deaths,
                        times=path_times, weights=weights)
    info = dict(case=case, n=n, m=m, final_time=final_time, dt=dt, saved_dt=10 * dt,
                z=float(grid.xyz[2][np.argmin(abs(grid.xyz[2] - .6))]),
                heat_energies=[float(grid.energy[np.argmin(abs(grid.energy - e))]) for e in (2, 5)],
                tracer_dt=.0025, path_dt=.02, path_shape=list(paths.shape),
                particle_removal="spatial_box_only", tt_energy_range=[grid.e_min, grid.e_max],
                low_energy_extension="Tracer cooling and diffusion continue below E=1 using the same coefficient laws; no TT field is defined there.",
                path_file=f"{case}-paths.bin", path_times=path_times.tolist(),
                death_times=np.asarray(deaths).tolist(), weights=weights.tolist(),
                markers_per_band=arrays["initial_points"].shape[1], tracer_validation=stats,
                tt_validation=records, times=arrays["times"].tolist(), energy=grid.energy.tolist())
    for key in ("heatmaps", "spectrum", "mass", "band_mass"):
        # Six significant figures are sufficient for display; originals remain float64.
        info[key] = json.loads(json.dumps(arrays[key].tolist(), default=float), parse_float=lambda v: float(f"{float(v):.6g}"))
    (viewer_data / f"{case}.json").write_text(json.dumps(info, separators=(",", ":")))
    print(case, stats, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("single", "multimode", "localized", "all"), default="all")
    parser.add_argument("--refresh-only", action="store_true", help="Copy viewer assets without rebuilding data")
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    cases = ("localized", "single", "multimode") if args.case == "all" else (args.case,)
    for case in () if args.refresh_only else cases:
        build(case)
    viewer = OUT / "viewer"
    template = ROOT / "animation_viewer"
    shutil.copytree(template, viewer, dirs_exist_ok=True)
    colors = {name: colormaps[cmap](np.linspace(0, 1, 256))[:, :3].tolist()
              for name, cmap in (("energy", "turbo"), ("density", "viridis"))}
    (viewer / "colors.json").write_text(json.dumps(colors))


if __name__ == "__main__":
    main()
