Cosmic-ray diffusion and cooling
================================

Three source-free models are solved in the dimensionless box (0,1)^3:
I: constant diffusion; II: energy-dependent diffusion; III: diffusion and
quadratic energy cooling. All spatial faces have N=0. At E=10 the value is
zero; E=1 is an outflow unknown for cooling, not a zero-density boundary.

Run from this directory using the course environment::

    ../venv/bin/python -B -m unittest discover -s tests -q
    ../venv/bin/python -B run.py
    ../venv/bin/python -B plot_results.py

The main experiment uses n=4,8,16,32,64,128 interior points per spatial coordinate,
with m=4n energy unknowns. Spatial grids are uniform, with h=1/(n+1).
Energy nodes remain logarithmic on [1,10]. All runs use T=0.2, 20 steps,
and dt=0.01. Full-grid runs stop at n=16 to limit cached sparse-LU storage;
the tensor solvers continue to n=128 for all three initial cases and models.
Missing full-grid points are not estimates.
Use --repeats 3 to repeat timings; the default is one exploratory measurement
per configuration in a separate process. Numerical-library threads are one.

Methods
-------
full: complete density array, cached sparse-LU diffusion solves.
tt: four-core TT density, Kronecker-sum operators, two-site DMRG.
mpo: four-core TT density, bond-two MPO diffusion operators, two-site DMRG.
qtt: binary-core TT density, quantized MPO diffusion and cooling operators.

MPO is an operator format, not an alternative density format. QTT means
quantized tensor train. Its bits are ordered most-significant first within
x, y, z, E; grid mode sizes must be powers of two. No grid padding is used.
The MPO implementation follows lecture contractions but adds matrix-free CG
for local systems larger than 512 unknowns. It is not the unmodified lecture
code. QTT cooling constructs only the small m-by-m energy map, never the
full spatial-energy matrix. All methods use identical Strang/CN updates.

Constants
---------
Lx=Ly=Lz=1, Emin=1, Emax=10, Eref=1, D0=0.01, delta=0.5, b0=0.1.
Model I uses delta=0; Models I and II have b0=0. Q=0 for every active test.
Initial spectra: g_alpha(E)=E^(-alpha)*(1-E/10)^4; amplitude scale is one.
Single: Phi111*g3. Multimode: Phi111*g3 + .02*Phi212*g2.5 + .015*Phi132*g2.
Localized: g3 times the product sin(pi*x)*exp(-((x-c)/.18)^2), with centers
(.4,.5,.6). Width .18 is the exponent's scale, not its standard deviation.

All arithmetic is float64. DMRG relative residual tolerance is 1e-9; local
solve and truncation tolerances are 1e-13; state rank cap is 64; at most 12
complete sweeps. CG uses a diagonal preconditioner, rtol=1e-13, atol=0,
maxiter=1000. MPO quantization tolerance is 1e-13. The localized reference
uses 64 sine modes and 256 Gauss-Legendre nodes; independent characteristic
quadrature uses epsabs=1e-14, epsrel=1e-12. Tests check a 96/512 reference.

Reported metrics
----------------
Error: relative weighted L2 norm ||N-Nref||_w / ||Nref||_w. Spatial weights
are hx*hy*hz; energy weights are trapezoidal. A percentage is 100 times this
value. The absolute error numerator is not an additional reported metric.
Runtime: setup + time evolution, excluding imports, reconstruction, reference
calculation, and plotting. Storage: bytes of final density entries/cores.
Memory: peak process RSS after evolution, before reconstruction or reference
evaluation, consistently at every resolution. It includes library overhead.
Modal errors use weighted TT contractions; localized errors use energy slices.
Ranks: all final state bond ranks. MPO operator ranks are different objects.
Residuals and TT/full discrepancies are internal validation checks only.

Files
-----
cosmic_rays/model.py: equations, initial data, modal references, weighted error.
cosmic_rays/reference.py: localized continuous sine-series reference.
cosmic_rays/operators.py: finite differences, integrated cooling CN, full solver.
cosmic_rays/tensor_train.py: TT algebra and Kronecker-operator DMRG.
cosmic_rays/mpo.py: MPO construction, application, environment contractions, DMRG.
cosmic_rays/qtt.py: splitting coordinate indices into binary cores.
cosmic_rays/solvers.py: shared time evolution and solver adapters.
run.py: isolated-process experiments and explicit parameter metadata.
plot_results.py: method comparisons, spatial maps, and energy/spatial slices.

Physical interpretation
-----------------------
All plotted quantities are dimensionless. These are decaying initial-value
problems, not calibrated Galactic injection spectra. Faster diffusion at
higher energy broadens localized profiles and permits faster boundary escape.
Cooling transports density toward lower energy; it does not simply attenuate
every energy by one common factor. At T=.2 the characteristic upper front is
10/(1+.1*10*.2)=8.333333. An integrated spectrum is not an observer spectrum.

Scope
-----
Manufactured-source experiments have been removed from the active Python
code. Manufactured solutions, spectral discretization, reacceleration,
Galactic winds, and calibrated physical source spectra are future research.
Old measurements and comparison scripts are historical, not inputs to the
current report. The report uses results_current only.

Animations
----------
The current browser lab includes single-mode, multimode and localized data
for all three models. It uses n=32,m=128, T=5 and dt=.01 (500 CN steps).
TT/MPO fields are saved every .1; separate Brownian particle paths are
recorded every .02 with absorption substeps of .0025. The report experiments
are unchanged. Use the same course Python environment as the experiments::

    python -B export_lab.py
    python -B view_animation.py --open

The output directory is ../output/animation. The offline lab has 3D,
heatmap and spectrum tabs, initial-condition selection, play/pause, time
seeking, speed controls, initial energy cohorts, camera rotation and trails.
The 3D tab shows TT-range mass and weighted mass at all energies in two rows;
the heatmap tab shows both energy slices on the same spatial plane at once.
It uses Raleway and the Orbit Lab palette, with local KaTeX equations.
After editing viewer files, use export_lab.py --refresh-only. Cached TT
fields are reused by export_lab.py; it regenerates only tracer/display data.

The 3D tracers are an independent stochastic illustration of the same PDE,
initialized from TT samples; they are not trajectories extracted from TT
cores. Equal initial counts per energy band have different physical weights.
Heatmaps and integrated spectra are TT/MPO results. Per-case numerical
validation and raw TT cores are in ../output/animation/lab_data.

Tracers continue moving and cooling below E=1 using the same coefficient
laws. They turn magenta and are labeled outside the TT energy range; only
spatial boundary crossings remove them. TT fields remain on [1,10]. Tracer
mass is restricted to that energy range before any TT comparison; spatial
survival and the below-range mass are recorded separately in case metadata.

The original T=.2 movie artifacts remain available on disk, with no links
or embedded movies on the lab page. Rebuild those optional short movies::

    python -B export_animation.py
    python -B render_animation.py

FFmpeg is needed only for MP4 encoding. Install optional requirements from
requirements-animation.txt when ffmpeg is not on PATH. A project-local
installation under .cache/animation-tools is also recognized. The solver's
four direct dependencies have not changed. Three.js r180 and its MIT license
are vendored under animation_viewer/vendor; the viewer requires no CDN.

The output README.txt explains the data, numerical checks, display scaling,
and the distinction between density markers and particle trajectories.
Original T=.2 final movie states are checked against existing saved TT arrays.
