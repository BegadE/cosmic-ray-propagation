# Cosmic-ray propagation: Beamer presentation

Open **main.tex** as the main document. The project is self-contained. There are 94 main frames and 27 backup frames. The analytical-reference section keeps its first amplitude-separation slide, adds a coverage slide and uses one solution-summary slide per initial profile. Detailed derivations are in backup. The numerical-methods section develops diffusion first, derives the Model III cooling matrices, combines the symmetric diffusion--cooling step. The splitting-order and stability explanations are in backup. A separate solver section walks through full-grid LU, TT/Kronecker, TT/MPO and QTT/MPO, including object types, right-hand sides, a brief DMRG solve statement, cooling and convergence checks. The DMRG derivations, local contractions and sweep details are in backup. Seven section roadmaps and a numbered, linked table of contents provide navigation. The results section opens with a comparison overview and uses title-only dividers for its five benchmark groups. The three-model comparison follows the annotated full transport equation. The main talk ends with References and a Thank you slide, followed by backup. Backup material follows its order of relevance in the main talk: physics and spectral motivation, analytical references, discretization, full-grid LU, tensor solvers and benchmark details. Each benchmark shows three plot-only slides with bottom legends, followed by one summary across profiles. The initial spectrum and profile plot slides also contain only their titles and figures; profile definitions are in backup. Spatial modes and the energy spectrum are introduced before the initial profiles, and a cooling-balance explanation follows the three models. The expanded route is approximately 50 minutes, including a two-minute lab demonstration and leaving DMRG derivations for discussion.

## Build

In Codex, open this folder in the LaTeX editor and compile. Alternatively, use either command from this folder:

```sh
tectonic main.tex
```

```sh
latexmk -pdf main.tex
```

For Overleaf, upload the source ZIP, select `main.tex`, and use pdfLaTeX. All figures are already included, so Python is only needed when rebuilding figures after data changes.

## Edit

- `main.tex`: the short template, cover, colors and three layouts.
- `sections/`: the slide content, grouped by topic.
- `workflow.tex`: the shared six-column TikZ workflow.
- `notes/`: speaking cues and source locators, attached to their original frames with `\note`.
- `speaker-notes.md`: the same presenter notes in a readable companion file.
- `assets/`: vector figures, original template artwork, illustration and app snapshot.
- `data/`: the full 189 benchmark records and physical line-plot data.
- `rebuild_figures.py`: regenerate all 45 benchmark panels, four initial-profile panels and four physical line/spectrum panels.

The section-cover and content backgrounds are vector artwork extracted from `crppp_m770.pptx`. The cover retains the supplied university logo, blue geometry and rule. The transition retains the patterned bands. The white content layout uses the same footer. Text and mathematics use Computer Modern Sans and Computer Modern, matching the primary font families in `NAB_6_Statistics.pdf`.

The template intentionally uses standard Beamer with a small set of color and layout definitions. No custom class or theme package is required. Text, equations, tables and diagrams remain LaTeX source. Plots are vector PDFs, with their data and regeneration script included.

To show notes on a second screen, replace `\setbeameroption{hide notes}` with `\setbeameroption{show notes on second screen=right}`. A separate notes handout can use `\setbeameroption{show only notes}`.

To regenerate the vector plots:

```sh
python -m pip install numpy matplotlib
python rebuild_figures.py
```

The spatial heatmap figure is preserved from the project analysis. Cover illustration provenance is recorded in `assets/cover-image-prompt.txt`; the image is a generated concept illustration, not an observational photograph.
