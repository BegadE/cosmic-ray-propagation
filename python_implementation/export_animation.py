"""Export synchronized TT/MPO snapshots: python -B export_animation.py.

The default repeats the localized Section 6.4 calculation, saving every step.
This is diagnostic work and never changes the benchmark measurements.
"""

import os
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[name] = "1"

import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import shutil

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parent / ".cache" / "matplotlib"))

import numpy as np
import torch
from matplotlib import colormaps

from cosmic_rays.animation import BANDS, inspect_snapshot, saved_state_error
from cosmic_rays.model import Grid, Model
from cosmic_rays.solvers import evolve

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "output" / "animation"


def export(output=OUT, n=32, m=128, steps=20, per_band=600):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    grid = Grid(n=n, m=m)
    times = np.linspace(0, .2, steps + 1)
    fields, archive, checks = [], {}, []
    for number in (1, 2, 3):
        frames, states, diagnostics = [], [], []

        def snapshot(step, time, state):
            fields_at_time = inspect_snapshot(state, grid, per_band)
            frames.append(fields_at_time)
            diagnostics.append(fields_at_time["diagnostics"])
            states.append([g.detach().cpu().clone() for g in state])
            print(f"Model {number}: saved TT state {step:02d}/{steps}, t={time:.3f}", flush=True)

        run = evolve(grid, Model(number), "localized", steps=steps,
                     backend="mpo", reconstruct=False, on_snapshot=snapshot)
        residual = max(row["residual"] for row in run.history)
        if residual > 1e-9:
            raise RuntimeError("The exported evolution failed its DMRG residual check.")
        masses = np.array([f["mass"] for f in frames])
        if np.any(np.diff(masses) > 1e-8 * masses[0]):
            raise RuntimeError("Source-free total mass increased materially.")
        comparison = None
        saved = ROOT / "results_current" / f"localized_model{number}.npy"
        if n == 32 and m == 128 and steps == 20 and saved.exists():
            comparison = saved_state_error(run.state, np.load(saved, mmap_mode="r"), grid)
            if comparison > 1e-8:
                raise RuntimeError("The exported final state disagrees with the saved TT result.")
        checks.append(dict(model=number, largest_residual=residual,
                           saved_final_relative_difference=comparison,
                           remaining_mass_fraction=float(masses[-1] / masses[0]),
                           diagnostics=diagnostics))
        fields.append(frames)
        archive[f"model{number}"] = dict(states=states, history=run.history)
    for model in fields[1:]:
        np.testing.assert_array_equal(model[0]["heatmaps"], fields[0][0]["heatmaps"])
        np.testing.assert_array_equal(model[0]["points"], fields[0][0]["points"])

    arrays = {key: np.array([[f[key] for f in model] for model in fields])
              for key in ("heatmaps", "spectrum", "mass", "band_mass", "points")}
    display_errors = {key: float(np.max(np.abs(value - value.astype(np.float32))))
                      / max(float(np.max(np.abs(value))), np.finfo(float).tiny)
                      for key, value in arrays.items()}
    if max(display_errors.values()) > 1e-6:
        raise RuntimeError("Float32 display export lost too much accuracy.")
    first = fields[0][0]
    metadata = dict(grid=asdict(grid), models=[asdict(Model(k)) for k in (1, 2, 3)],
                    backend="mpo", case="localized", Q=0, final_time=.2,
                    steps=steps, dt=.2 / steps, tolerance=1e-9,
                    truncation_tolerance=1e-13, max_rank=64, seed=20261209,
                    centers=[.4, .5, .6], exponent_width=.18, alpha=3,
                    cutoff_power=4, energy_bands=BANDS, markers_per_band=per_band,
                    heat_energies=grid.energy[first["heat_indices"]].tolist(),
                    z=float(grid.xyz[2][first["z_index"]]),
                    sampling="Equal counts per energy band; marker weight = band_mass / count. "
                             "Sub-cell position jitter is display-only; no particle trajectories.",
                    interpolation="Linear between saved density fields; cross-fade marker clouds.",
                    mass="Spatial rectangle/trapezoidal weights and trapezoidal energy weights.",
                    dtype="float64 numerical fields; float32 browser display",
                    display_relative_max_errors=display_errors,
                    source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in (ROOT / "cosmic_rays").glob("*.py")},
                    validation=checks)
    np.savez_compressed(output / "fields.npz", times=times, energy=grid.energy,
                        coords=np.r_[0, grid.xyz[0], 1], **arrays)
    torch.save(dict(metadata=metadata, times=times.tolist(), **archive), output / "tt_snapshots.pt")
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2))
    # JSON is only a display export; original fields and TT cores stay float64.
    viewer_data = dict(metadata=metadata, times=times.tolist(), energy=grid.energy.tolist(),
                       coords=np.r_[0, grid.xyz[0], 1].tolist(),
                       colors={name: colormaps[cmap](np.linspace(0, 1, 256))[:, :3].tolist()
                               for name, cmap in (("energy", "turbo"), ("density", "viridis"))})
    for key, value in arrays.items():
        viewer_data[key] = np.asarray(value, dtype=np.float32).tolist()
    viewer = output / "viewer"
    viewer.mkdir(exist_ok=True)
    (viewer / "data.json").write_text(json.dumps(viewer_data, separators=(",", ":")))
    template = ROOT / "animation_viewer"
    for name in ("index.html", "main.js", "style.css"):
        if (template / name).exists():
            shutil.copy2(template / name, viewer / name)
    if (template / "vendor").exists():
        shutil.copytree(template / "vendor", viewer / "vendor", dirs_exist_ok=True)
    print("Export complete:", output, flush=True)
    for check in checks:
        print(f"Model {check['model']}: saved-state difference "
              f"{check['saved_final_relative_difference']}, remaining mass "
              f"{check['remaining_mass_fraction']:.6f}", flush=True)
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--n", type=int, default=32)
    parser.add_argument("--m", type=int, default=128)
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--markers", type=int, default=600, help="Markers per energy band")
    args = parser.parse_args()
    export(args.output, args.n, args.m, args.steps, args.markers)
