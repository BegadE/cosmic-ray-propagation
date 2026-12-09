Current report: main.tex, Sections 1-7.

Build after running the current experiments and plots:
    python3 generate_results_tables.py
    tectonic --keep-logs --outdir build main.tex

Active results come only from ../python_implementation/results_current.
Archived data and old generated tables are not inputs to this report.
Section 3 specifies all three initial cases and their boundary conditions.
Section 5 distinguishes TT states, MPO operators, and full QTT evolution.
Section 7 collects manufactured solutions, spectral methods, winds,
reacceleration, and calibrated physical spectra as future research.

Revision of 9 December 2026:
Spatial grids are n=4,8,16,32,64,128, with m=4n energy intervals.
All 36 n=4 configurations were measured in fresh processes; the previous
153 measurements are preserved. Rank auditing includes all six grids.
The report has 30 PDF pages, including cover, contents, and references,
with 11-point body text. All mathematical sections and proofs remain.
Report comparison figures use the shorter report_compact variants;
the original full-size comparison figures remain in results_current.
Final PDF: ../output/pdf/cosmic_ray_propagation_report.pdf
Talk and animation plans: ../output/plans/
