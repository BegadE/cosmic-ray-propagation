Current report: main.tex, Sections 1-7.

Rebuild this report from the saved measurements (no new simulations):
    python3 generate_results_tables.py
    tectonic --keep-logs --outdir build main.tex

The source archive includes the figures needed to compile directly.
Regenerating figures requires the repository's results_current directory,
including the three saved n=32 localized state arrays.

Active results come only from ../python_implementation/results_current.
Archived data and old generated tables are not inputs to this report.
Section 3 specifies all three initial cases and their boundary conditions.
Section 5 distinguishes TT states, MPO operators, and full QTT evolution.
Section 7 states the conclusions, limitations, and priority next experiments,
then discusses manufactured sources, spectral methods, and physical extensions.

Revision of 12 December 2026:
Spatial grids are n=4,8,16,32,64,128, with m=4n energy intervals.
All 36 n=4 configurations were measured in fresh processes; the previous
153 measurements are preserved. Rank auditing includes all six grids.
The published Overleaf report has 34 PDF pages, including cover, contents, and references,
using the binary-star Overleaf template: 10-point CM Bright text, sans-serif
math, one-and-a-half spacing, and its margins, headings, link colors, and cover.
The user explicitly approved exceeding 30 pages to match the template exactly. Core derivations and proofs are retained; repeated
introductory explanations and the three long localized-only tables are
replaced by concise text and cross-profile summary tables.
Report comparison figures are generated directly from the saved JSON with
larger labels, shared headings, consistent colors, and bottom legends.
The original full-size comparison figures remain in results_current.
Numerical measurements, solver implementations, and presentation are unchanged.
The earlier editorial review describes the compact 29-page design before the
Overleaf-template request. Its historical source is editorial_review.tex:
    tectonic --keep-logs --outdir build editorial_review.tex
Editorial review PDF: ../output/pdf/cosmic_ray_report_review.pdf
Final PDF: ../output/pdf/cosmic_ray_propagation_report.pdf
Talk and animation plans: ../output/plans/

Equation and notation proofread:
Removed two literal "otag" fragments from the diffusion-operator display;
the three-line identity now has one equation number. Subsequent numbers
and references are regenerated automatically. Dimensionless density is
written as N-hat and the grid time index as ell, reserving n for spatial
counts. Residual notation, matrix typography, equation punctuation, and
the definitions of the weighted-norm array and solver acronyms are consistent.

Web-app production and publishing are documented in Section 6.8.
Overleaf-ready editable files: ../output/overleaf/
Target project: https://www.overleaf.com/project/6b1d640c0d2bcc68085c1ea0

The published PDF is the pdfLaTeX build downloaded from Overleaf. Local
Tectonic builds use XeTeX and can paginate differently (34 pages).

Figure and table placement revision:
Each benchmark has its own subsection with fixed-position figures and tables.
Runtime and final density storage have separate, compact cross-model tables.
Subsection float barriers protect the rest of the report; physical-result
figures stay together. Future-work wording is tightened to avoid an isolated
concluding line, and references follow naturally without a forced page break.
