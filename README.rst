Cosmic-ray Propagation Lab
=========================

A mathematics course project comparing finite differences and Crank-Nicolson
time evolution with ordinary tensor trains, MPO operators and quantized
tensor trains. Three source-free cosmic-ray transport models isolate constant
diffusion, energy-dependent diffusion and diffusion with quadratic cooling.

The interactive lab includes 3D stochastic particle paths, TT spatial slices
at two energies, and TT integrated spectra for single-mode, multimode and
localized initial densities. All settings are in the left sidebar.

`Open the interactive lab <https://begade.github.io/cosmic-ray-propagation/>`_
or browse the `GitHub repository <https://github.com/BegadE/cosmic-ray-propagation>`_.

Read the `project report <https://github.com/BegadE/cosmic-ray-propagation/blob/main/output/pdf/cosmic_ray_propagation_report.pdf>`_
or the `course presentation <https://github.com/BegadE/cosmic-ray-propagation/blob/main/output/pdf/cosmic_ray_propagation_beamer.pdf>`_.
The report explains the web app's data export, browser implementation,
and GitHub Pages publication in Section 6.8.

View the lab locally
-------------------
The committed docs directory is a complete static website, including all
display data and third-party dependencies. No Python packages are needed
to view it, and nothing is computed on a remote server::

    python3 -m http.server 8000 --directory docs

Open http://localhost:8000/ in a browser. The live site is published with
GitHub Pages using the main branch and the /docs publishing folder.

What the displays mean
----------------------
Heatmaps and spectra are numerical TT/MPO results. Moving particles are an
independent Monte Carlo illustration of the same diffusion-cooling equation,
initialized from the TT density; they are not trajectories extracted from TT
cores. Initial energy bands have equal sample counts for visibility and
different physical weights. Counts of colored dots are not physical masses.

Particles keep moving and cooling below E=1 under extrapolated coefficient
laws. These particles are magenta and explicitly outside the TT energy range.
Only spatial escape removes them. The 3D tab reports two mass fractions:

* TT mass in the box and energy interval [1,10].
* Weighted particle mass in the box at all energies, including E<1.

Both are percentages of the initial mass. Spatial absorption applies to both;
the second row has no removal at the lower energy cutoff.

Numerical scope
---------------
The report benchmarks end at T=.2 with dt=.01. The separate visualization
dataset extends to T=5 with the same TT time step, on 32^3 spatial unknowns
and 128 energy unknowns. Its TT fields are saved every .1, and particle paths
every .02, with absorption substeps of .0025. These dimensionless examples
illustrate transport; they are not calibrated Galactic predictions.

Reproduce the calculations
-------------------------
Use Python with the packages in python_implementation/requirements.txt::

    python3 -m venv .venv
    .venv/bin/python -m pip install -r python_implementation/requirements.txt
    cd python_implementation
    ../.venv/bin/python -B -m unittest discover -s tests -q
    ../.venv/bin/python -B run.py
    ../.venv/bin/python -B plot_results.py
    ../.venv/bin/python -B export_lab.py

The report comparison uses n=4,8,16,32,64,128 and m=4n. Full-grid solves stop
at n=16. The three tensor solvers continue through n=128. Saved measurements,
plots and the independent rank audit are included; large intermediate states
and historical runs are omitted and can be regenerated.

To update the published static files after rebuilding the lab::

    ../.venv/bin/python -B prepare_pages.py

Project files
-------------
python_implementation/: numerical models, solver implementations, checks,
experiments, plotting and lab exporters.
cosmic_ray_report/: report LaTeX sources, figures and comparison tables.
output/pdf/cosmic_ray_propagation_report.pdf: the compiled report.
docs/: the standalone interactive lab served by GitHub Pages.

Acknowledgments
---------------
The transport formulation and loss discretization are motivated by Evoli
et al., DRAGON2 I, JCAP 2017(02)015, doi:10.1088/1475-7516/2017/02/015.
The report contains the mathematical derivations and full references.
Three.js and KaTeX are distributed under their bundled MIT licenses;
Raleway is distributed under its bundled SIL Open Font License.
