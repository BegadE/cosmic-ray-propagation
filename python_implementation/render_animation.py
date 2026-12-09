"""Render presentation-ready heatmap and 3D movies from exported TT fields.

Run export_animation.py first. The optional imageio-ffmpeg package supplies
an encoder when ffmpeg is not installed; the solver has no new dependency.
"""

import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache" / "matplotlib"))

import argparse
import itertools
import json
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.colors import LogNorm
import numpy as np

OUT = ROOT.parent / "output" / "animation"
BLUE = "#173e67"
MODEL_COLORS = ("#2878b5", "#e17c20", "#8852a8")
TITLES = ("I  Constant diffusion", "II  Energy-dependent diffusion", "III  Diffusion + cooling")


def encoder():
    executable = shutil.which("ffmpeg")
    if executable is None:
        sys.path.insert(0, str(ROOT / ".cache" / "animation-tools"))
        try:
            import imageio_ffmpeg
        except ImportError as error:
            raise RuntimeError("Install optional imageio-ffmpeg or put ffmpeg on PATH.") from error
        executable = imageio_ffmpeg.get_ffmpeg_exe()
    matplotlib.rcParams["animation.ffmpeg_path"] = executable


def frame_position(index, count, times):
    position = np.clip((index / max(count - 1, 1) - .07) / .86, 0, 1) * (len(times) - 1)
    first = min(int(position), len(times) - 2)
    return first, float(position - first)


def interpolate(values, first, blend):
    return (1 - blend) * values[:, first] + blend * values[:, first + 1]


def heading(fig, title, subtitle):
    fig.text(.065, .955, title, fontsize=24, weight="bold", color=BLUE)
    fig.text(.065, .919, subtitle, fontsize=11, color="#53616d")
    return fig.text(.94, .955, "t = 0.000", ha="right", fontsize=18, color=BLUE)


def heatmap_scene(data, metadata):
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    gs = fig.add_gridspec(3, 4, width_ratios=[1, 1, 1, .045],
                         height_ratios=[1, 1, .5], left=.065, right=.94,
                         bottom=.11, top=.855, wspace=.25, hspace=.32)
    clock = heading(fig, "Cosmic-ray diffusion and cooling",
                    f"TT / MPO  |  localized initial density  |  n={metadata['grid']['n']}, "
                    f"m={metadata['grid']['m']}  |  z={metadata['z']:.3f}")
    energies = np.array(metadata["heat_energies"])
    displayed = data["heatmaps"] * energies[None, None, :, None, None] ** 3
    images = []
    for row, energy in enumerate(energies):
        maximum = float(displayed[:, :, row].max())
        for model in range(3):
            ax = fig.add_subplot(gs[row, model])
            mesh = ax.pcolormesh(data["coords"], data["coords"],
                                 displayed[model, 0, row].T, cmap="viridis",
                                 vmin=0, vmax=maximum, shading="gouraud", rasterized=True)
            ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="x" if row == 1 else "", ylabel="y", aspect="equal",
                   xticks=[0, .5, 1], yticks=[0, .5, 1])
            title = f"{TITLES[model]}\n" if row == 0 else ""
            ax.set_title(f"{title}E = {energy:.2f}", fontsize=10, pad=7)
            images.append(mesh)
        fig.colorbar(mesh, cax=fig.add_subplot(gs[row, 3]), label="E³ N")
    ax = fig.add_subplot(gs[2, :3])
    spectrum = data["spectrum"] * data["energy"][None, None, :] ** 3
    ax.plot(data["energy"], spectrum[0, 0], "--", color="#777777", lw=1.3, label="Initial")
    lines = [ax.plot(data["energy"], spectrum[k, 0], color=MODEL_COLORS[k], lw=2,
                     label=f"Model {'I' * (k + 1)}")[0] for k in range(3)]
    front = ax.axvline(10, color=MODEL_COLORS[2], ls=":", lw=1.4)
    ax.set(xlim=(1, 10), ylim=(0, spectrum.max() * 1.08), xlabel="Energy E",
           ylabel="E³ ∫ N dV")
    ax.text(.44, .96, "Spatially integrated spectrum", ha="center", va="top",
            transform=ax.transAxes, fontsize=11, color=BLUE)
    ax.grid(alpha=.16)
    ax.legend(loc="upper right", ncol=4, frameon=False, fontsize=9)
    fig.text(.065, .045, "Fixed scales across time and models  •  Zero spatial boundaries  •  Q = 0",
             fontsize=11, color="#53616d")
    fig.text(.94, .045, "Dimensionless benchmark", ha="right", fontsize=10, color="#53616d")

    def update(first, blend):
        time = (1 - blend) * data["times"][first] + blend * data["times"][first + 1]
        values = interpolate(displayed, first, blend)
        for row in range(2):
            for model in range(3):
                images[row * 3 + model].set_array(values[model, row].T)
        values = interpolate(spectrum, first, blend)
        for model, line in enumerate(lines):
            line.set_ydata(values[model])
        front.set_xdata([10 / (1 + time)] * 2)
        clock.set_text(f"t = {time:.3f}")
    return fig, update


def project(points, yaw=.72, pitch=.40):
    """Shared orthographic 3D camera for the recorded point-cloud view."""
    points = np.asarray(points) - .5
    x = np.cos(yaw) * points[..., 0] - np.sin(yaw) * points[..., 1]
    horizontal = np.sin(yaw) * points[..., 0] + np.cos(yaw) * points[..., 1]
    y = np.cos(pitch) * points[..., 2] - np.sin(pitch) * horizontal
    depth = np.sin(pitch) * points[..., 2] + np.cos(pitch) * horizontal
    return np.stack((x, y), axis=-1), depth


def cloud_scene(data, metadata):
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    clock = heading(fig, "Three models, one initial cloud",
                    "3D density markers from TT / MPO  |  colour = current energy  |  shared camera")
    axes, scatters, mass_labels = [], [], []
    corners = np.array(list(itertools.product((0, 1), repeat=3)))
    projected, _ = project(corners)
    norm = LogNorm(1, 10)
    cmap = matplotlib.colormaps["turbo"]
    for model in range(3):
        ax = fig.add_axes([.025 + model * .325, .27, .30, .55])
        ax.set(xlim=(-.82, .82), ylim=(-.72, .78), aspect="equal")
        ax.axis("off")
        for i, a in enumerate(corners):
            for j in range(i + 1, len(corners)):
                if np.count_nonzero(a != corners[j]) == 1:
                    ax.plot(*projected[[i, j]].T, color="#bcc7d0", lw=.8, zorder=0)
        origin, _ = project(np.array([[0, 0, 0]]))
        ax.text(*origin[0], "0", fontsize=9, color="#66717c")
        for axis, label in enumerate("xyz"):
            end = np.eye(3)[axis]
            position, _ = project(end[None, :])
            ax.text(*position[0], label, fontsize=11, color=BLUE)
        ax.set_title(TITLES[model], fontsize=13, color=BLUE, pad=18)
        scatters.append(ax.scatter([], [], s=8, edgecolors="none"))
        mass_labels.append(ax.text(.5, -.04, "", ha="center", transform=ax.transAxes,
                                   fontsize=12, color=BLUE))
        axes.append(ax)
    cax = fig.add_axes([.29, .19, .42, .02])
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax,
                      orientation="horizontal", ticks=[1, 2, 5, 10])
    cb.ax.set_xticklabels(["1", "2", "5", "10"])
    cb.set_label("Energy E  (fixed logarithmic colour scale)", fontsize=11)
    fig.text(.5, .09, "Density markers, not particle paths. Equal samples per energy band for visibility.",
             ha="center", fontsize=11, color="#53616d")
    fig.text(.5, .055, "Opacity follows each band's mass relative to its initial value. No frame renormalization.",
             ha="center", fontsize=10, color="#53616d")
    initial_band_mass = data["band_mass"][:, 0]

    def update(first, blend):
        time = (1 - blend) * data["times"][first] + blend * data["times"][first + 1]
        for model, scatter in enumerate(scatters):
            clouds = data["points"][model, first:first + 2]
            positions, depth = project(clouds[..., :3].reshape(-1, 3))
            colors = cmap(norm(clouds[..., 3].reshape(-1)))
            fractions = data["band_mass"][model, first:first + 2] / initial_band_mass[model]
            opacity = .43 * fractions * np.array([1 - blend, blend])[:, None]
            colors[:, 3] = np.repeat(opacity, clouds.shape[2]).ravel()
            order = np.argsort(depth)
            scatter.set_offsets(positions[order])
            scatter.set_facecolors(colors[order])
            mass = ((1 - blend) * data["mass"][model, first]
                    + blend * data["mass"][model, first + 1]) / data["mass"][model, 0]
            mass_labels[model].set_text(f"Mass in domain: {100 * mass:.1f}%")
        clock.set_text(f"t = {time:.3f}")
    return fig, update


def render(output=OUT, kind="both", fps=24, duration=24, dpi=120):
    if duration <= 0 or fps < 1 or dpi < 30:
        raise ValueError("Use positive duration/fps and dpi >= 30.")
    encoder()
    plt.rcParams.update({"font.size": 10, "axes.labelcolor": BLUE, "axes.titlecolor": BLUE,
                         "axes.spines.top": False, "axes.spines.right": False})
    output = Path(output)
    with np.load(output / "fields.npz") as saved:
        data = dict(saved)
    metadata = json.loads((output / "metadata.json").read_text())
    template = ROOT / "animation_viewer"
    for name in ("index.html", "main.js", "style.css"):
        if (template / name).exists():
            shutil.copy2(template / name, output / "viewer" / name)
    count = round(fps * duration)
    scenes = {"heatmap": heatmap_scene, "cloud": cloud_scene}
    outputs = []
    for name in scenes if kind == "both" else (kind,):
        fig, update = scenes[name](data, metadata)
        update(0, 0)
        fig.savefig(output / f"{name}_initial.png", dpi=dpi)
        movie = output / f"{name}.mp4"
        writer = FFMpegWriter(fps=fps, codec="libx264", metadata={"title": f"TT propagation: {name}"},
                              extra_args=["-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
        with writer.saving(fig, str(movie), dpi):
            for index in range(count):
                update(*frame_position(index, count, data["times"]))
                writer.grab_frame(facecolor="white")
                if index % max(fps * 4, 1) == 0:
                    print(f"{name}: frame {index + 1}/{count}", flush=True)
        update(len(data["times"]) - 2, 1.)
        fig.savefig(output / f"{name}_final.png", dpi=dpi)
        plt.close(fig)
        outputs.append(dict(file=movie.name, frames=count, fps=fps, seconds=count / fps,
                            resolution=[16 * dpi, 9 * dpi]))
        print("Saved", movie, flush=True)
    movie_index = output / "movies.json"
    existing = json.loads(movie_index.read_text()) if movie_index.exists() else []
    changed = {row["file"] for row in outputs}
    outputs += [row for row in existing if row["file"] not in changed]
    movie_index.write_text(json.dumps(outputs, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--kind", choices=("heatmap", "cloud", "both"), default="both")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--duration", type=float, default=24)
    parser.add_argument("--dpi", type=int, default=120)
    args = parser.parse_args()
    render(args.output, args.kind, args.fps, args.duration, args.dpi)
