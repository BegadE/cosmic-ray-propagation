"""Copy the ready lab into /docs for static hosting with GitHub Pages.

Run export_lab.py first. Old movie exports and unused legacy display data
are intentionally not part of the published lab.
"""

from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent


def prepare():
    source = ROOT / "output" / "animation" / "viewer"
    destination = ROOT / "docs"
    for case in ("localized", "single", "multimode"):
        if not (source / "cases" / (case + ".json")).exists():
            raise FileNotFoundError("Run export_lab.py for all initial conditions first.")
    destination.mkdir(exist_ok=True)
    for name in ("index.html", "main.js", "style.css", "colors.json"):
        shutil.copy2(source / name, destination / name)
    for name in ("assets", "vendor", "cases"):
        shutil.copytree(source / name, destination / name, dirs_exist_ok=True)
    (destination / ".nojekyll").touch()
    print("Prepared static lab:", destination)


if __name__ == "__main__":
    prepare()
