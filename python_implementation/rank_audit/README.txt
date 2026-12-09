Rank audit of Figure 6

Reproduce with the project Python interpreter: python -B audit_ranks.py
The benchmark solver and report figures are not modified by this audit.

THEORETICAL STATEMENTS
For ordering (x,y,z,E), the minimal exact TT ranks are the matrix ranks of
the unfoldings x|yzE, xy|zE, xyz|E. Stored core dimensions can exceed these
ranks; truncated ranks also depend on tolerance.

For all six grids (n=4,8,16,32,64,128, m=4n):
Single mode: exact internal ordinary TT ranks (1,1,1), initially and later,
for all models, for both the analytical and exact-arithmetic discrete updates.
Specified three-mode combination: exact internal ranks (2,3,3). The first
cut has only two distinct x factors; all three xy factors and spectra are
independent on the grids in question. Spatial sine eigenspaces are invariant
under diffusion and energy-only cooling, so the discrete evolution preserves
this structure (absent exceptional exact cancellations).
Localized initial condition: exact ordinary TT ranks (1,1,1).
Localized analytical Model I: exact ordinary TT ranks (1,1,1) at every time.
Localized analytical Models II/III: conditional on energy the spatial tensor
is separable. Expanding over energy nodes gives bounds (min(n,m),
min(n*n,m),min(n*n*n,m)); these are upper bounds, not exact ranks.
Localized discrete CN: a diffusion half-step multiplies spatial sine
coefficients by (1-a*D(E)*lambda_sum)/(1+a*D(E)*lambda_sum), a=dt/4.
This rational function does not factor over the three spatial eigenvalues.
Thus even constant-diffusion Model I need not retain spatial rank one.
Model I retains exact space-versus-energy rank one. General discrete bounds
for localized Models II/III are (n,n*n,m) on these grids; these need not be
sharp. Small numerical ranks result from fast singular-value decay.

QTT uses the same unfolding-rank theorem after binary reshaping. Across
physical coordinate boundaries its exact ranks equal ordinary TT ranks.
Ranks within coordinates can be larger. A sampled sine has binary ranks
at most two, by the sine angle-addition formula. The uncooled alpha=3
spectrum on our logarithmic energy grid is a sum of five exponentials in
the grid index, giving QTT ranks at most five. Thus single-mode Model I
has maximum exact QTT rank at most 4 for n=4 or8 and at most5 on finer grids.
Cooling and rational CN factors generally remove this special finite-sum
formula. There is no universal exact rank of 8, 9, 29, or 48 for such data.
For D binary modes, every cut k always obeys r_k <= 2**min(k,D-k).

NUMERICAL CHECK
ranks.json compares all54 model/case/grid configurations with Figure6.
References use a discrete sine transform and the same CN multipliers and
energy recurrence, without DMRG. Modal references use exact invariant
subspaces. Localized references use all modes through n=32 and compare
32-mode and 40-mode coordinate expansions on finer grids. Expansion changes
are recorded and are numerical convergence evidence, not rigorous tail bounds.
Direct n=8 full-grid comparisons agreed within 9e-15 relative Frobenius norm.

Rounding tolerances are global relative Frobenius TT-SVD budgets (1e-9,
1e-11,1e-13); individual cut budgets are divided by sqrt(number_of_cuts).
These are constructive approximation ranks, not proofs of optimal ranks.
They differ from local DMRG truncation at 1e-13 with a 1e-9 linear residual
stopping test. Localized DMRG output is also compared with the independent
reference, and rounded again at 1e-9. QTT spot-check results are separate.
No physical weighted L2 PDE-error claim is made using these Frobenius norms.

References:
I. Oseledets, Tensor-Train Decomposition, SIAM J. Sci. Comput. 33 (2011),
2295-2317, doi:10.1137/090752286, especially Theorems 2.1 and 2.2.
B. Khoromskij, O(d log N)-Quantics Approximation of N-d Tensors in
High-Dimensional Numerical Modeling, Constructive Approximation 34 (2011),
257-280; https://www.mis.mpg.de/publications/preprint-repository/article/2009/issue-55
