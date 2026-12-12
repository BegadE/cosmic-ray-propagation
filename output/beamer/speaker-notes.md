# Presenter notes and sources

Original content is retained below. Seven brief workflow frames are added after the section covers.

## Original slide 1: Cosmic-Ray Propagation with Finite Differences and Tensor Trains

Notes
Target speaking time: 20 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Can we solve a four-dimensional transport problem accurately while storing far fewer numbers? The four coordinates are x, y, z and energy. Time is the evolution variable.
This expanded technical talk follows the derivation, numerical system and tensor algorithms, then compares all models and initial profiles before exploring the physical interpretation in the lab.


Sources
Report sections 1–7.
Cover illustration generated using the built-in image_gen tool. It is a conceptual illustration, not a measured particle trajectory or astronomical photograph. Prompt: output/presentation/assets/cover-image-prompt-v2.txt.

## Original slide 2: Project Road Map

Notes
Target speaking time: 30 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Read the workflow left to right. The initial-value problem feeds two independent branches: a continuous reference and a discrete evolution. They meet again in the error comparison.
The computational branch changes the representation of the density and operator while preserving the finite-difference equations. The final branch interprets the density through spatial fields, spectra, particle illustrations and mass balance.
We will return to this same map at every section, with unrelated stages gray.


Sources
Project report sections 1–7. Editable flowchart inspired by the supplied reference image.

## Original slide 3: Introduction

Notes
Target speaking time: 5 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Transition to introduction. The active colored column identifies the current work; gray columns keep the surrounding workflow visible.


Sources
Project report sections 1–7. Flowchart is an editable synthesis of the project, adapted in visual structure from the supplied workflow reference.

## Original slide 4: From cosmic rays to a density equation

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
A microscopic trajectory responds to the magnetic environment. A transport coefficient summarizes the effects of many such interactions on an averaged population.
The unknown is a differential number density per volume and energy. It is not a probability for one labeled particle, nor is it the same quantity as a detector flux.
We isolate spatial diffusion and cooling to verify the numerical method before adding a Galactic source population or more general coefficients.


Sources
Report: cosmic_ray_report/sections/01_introduction.tex

## Original slide 5: The full transport framework

Notes
Target speaking time: 50 seconds.
The equation labels distinguish spatial diffusion, convection, momentum diffusion (stochastic reacceleration), continuous losses, adiabatic momentum change, sources and reactions.
The same transport equation is expanded into separately labeled terms. The momentum-to-energy density transformation is now in the backup slides.
The three controlled transport models follow this slide directly.

Sources
Report introduction and Evoli et al. (2017), doi:10.1088/1475-7516/2017/02/015.

## Original slide 7: Three controlled transport models

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Model I evolves each energy slice with the same spatial operator. In Model II energy remains a label, but higher-energy slices spread faster.
Model III exchanges population between energy intervals. The plus sign in ∂E(bN) corresponds to negative particle energy velocity, dE/dt=−b.
There is no continuous source in these benchmarks. The nonlinear-looking E squared coefficient is a prescribed function of a coordinate, so the equation remains linear in the density.


Sources
Report: cosmic_ray_report/sections/02_models.tex

## Original slide 6: Problem formulation

Notes
Target speaking time: 5 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Transition to problem formulation. The active colored column identifies the current work; gray columns keep the surrounding workflow visible.


Sources
Project report sections 1–7. Flowchart is an editable synthesis of the project, adapted in visual structure from the supplied workflow reference.

## Original slide 8: Domain, parameters and boundaries

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Zero density on a spatial face permits an outward diffusive flux. It models escape, not a reflecting boundary.
For cooling, information enters from the high-energy endpoint and leaves at the low-energy endpoint. Only the upper density is prescribed. An additional zero density at E=1 would impose an inappropriate condition.
The spatial side lengths and coefficients are dimensionless choices for verification. The benchmark ends at .2; the separate visualization data extend to 5.


Sources
Report: cosmic_ray_report/sections/02_models.tex

## Original slide 9: Three boundary-compatible initial states

Notes
Target speaking time: 35 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
The single mode is a product of three fundamental sines. The specified multimode state adds two small modes with different spatial eigenvalues and energy slopes.
The localized state is the product over coordinates of sin(pi x) exp(−((x−c)/.18)²), multiplied by g3(E). Its width parameter is .18, and the Gaussian standard deviation before applying the sine is .18/sqrt(2).
All spatial factors vanish on the boundary. Although the localized shape has a narrow peak, its initial ordinary TT rank is one because it remains a product. The shared g-alpha definition appears next.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex

## Original slide 10: Energy spectrum, introducing g(E)

Notes
Target speaking time: 35 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
A power law near E to minus three is motivated by a simple steady, homogeneous loss-dominated example. Integrating dE(bN)+Q=0 gives N=b inverse times the integral of Q, so quadratic cooling steepens an injected index gamma by one. This motivates the test slope, not a universal physical law.
The compact polynomial cutoff differs from an astrophysical exponential cutoff. Its purpose is exact compatibility with the finite E=10 boundary. The value and first three derivatives match the zero extension.
The evolution itself is transient and source-free. The steady example only motivates the initial spectral shape.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex
Delahaye et al. (2010), doi:10.1051/0004-6361/201014225

## Original slide 11: Analytical reference solutions

Notes
Target speaking time: 5 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Transition to analytical reference solutions. The active colored column identifies the current work; gray columns keep the surrounding workflow visible.


Sources
Project report sections 1–7. Flowchart is an editable synthesis of the project, adapted in visual structure from the supplied workflow reference.

## Original slide 12: Separation gives an amplitude equation

Notes
Target speaking time: 50 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Each sine vanishes at the two faces of its coordinate. Its second derivative is minus the squared wave number times the same sine. The product therefore diagonalizes the box Laplacian.
Substituting N=Phi times a leaves an equation for the amplitude. At fixed energy, D(E) is a parameter in Models I and II, and the amplitude equation is an elementary decay ODE.
This construction uses finite-box eigenfunctions, not an infinite-space Gaussian formula. It therefore enforces the same spatial conditions as the numerical problem. Finer modes have larger lambda and decay faster, which expresses diffusion smoothing small-scale structure.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex

## Original slide 13: Single mode: Models I and II

Notes
Target speaking time: 50 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
The ODE solution is a(E,t)=g(E) exp(−lambda D t). Model I uses the constant coefficient D0, and Model II uses D(E).
For this single mode, the entire energy dependence remains in one function multiplying the same three sine factors. Thus the exact ordinary TT internal ranks remain (1,1,1). Energy-dependent diffusion does not automatically imply rank growth for every initial state.
Check the reference by substituting it into the PDE, evaluating the initial value at zero time and verifying all spatial boundaries.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex
Rank audit: python_implementation/rank_audit/README.txt

## Original slide 14: Cooling turns the PDE into an ODE

Notes
Target speaking time: 65 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
After separating the spatial mode, the derivative of the product b a prevents direct separation of time and energy. Define u=b a to remove the extra derivative of b.
The transport velocity in energy is minus b. Along a trajectory satisfying E prime = minus b(E), the chain rule gives the displayed decay ODE for u.
For b=b0 E squared, separation of variables gives 1/E(t)=1/Es+b0 t. Inverting this relation traces an observed energy back to its initial energy. The ODE then accumulates diffusion along that cooling trajectory.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex

## Original slide 15: Single mode: diffusion and cooling

Notes
Target speaking time: 65 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
The amplitude is g(Es) times b(Es)/b(E), multiplied by accumulated diffusion damping. For quadratic losses, the ratio is the same as the energy Jacobian (Es/E) squared. It is necessary to preserve particle number between energy intervals.
With D0=.01, b0=.1 and delta=.5, the diffusion integral is .2 times E to minus one half minus Es to minus one half. It is nonnegative, so the exponential damps a spatial mode.
The backward trajectory must reach the initial interval. Otherwise it hits the zero-inflow boundary and the solution is zero. Handle this branch before evaluating a singular departure energy. At t=.2 the upper front is 10/(1+.2)=8.333333.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex

## Original slide 16: Multimode references by superposition

Notes
Target speaking time: 50 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Use D0 instead of D(E) in the first formula for Model I. For Model III every mode shares the cooling departure energy and Jacobian, but its spatial eigenvalue changes the diffusion damping.
The mode indices give eigenvalues three, nine and fourteen times pi squared. The amplitudes and spectral slopes are exactly those used in the saved experiment.
The specified combination has ordinary exact internal ranks (2,3,3). There are only two distinct x factors, while the xy factors and spectra distinguish three components. Superposition supplies a richer test with an exact transient reference.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex
Rank audit: python_implementation/rank_audit/README.txt

## Original slide 17: Localized data: a continuous sine series

Notes
Target speaking time: 60 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Expand each sine-windowed Gaussian in the complete sine basis on the unit interval. Orthogonality gives a_k = 2 times the integral of f times sin(k pi x).
Each basis function evolves with its own exponential damping. We collect that one-dimensional evolved factor into U_c(x,S). The initial localized function is a product over x, y and z, so the three-dimensional solution becomes a product of these one-dimensional series.
The coefficients are evaluated independently of the finite-difference grid. The solver starts directly from the sampled product, not from a truncated sine expansion used by the reference.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex
Implementation: cosmic_rays/reference.py

## Original slide 18: Localized references for all three models

Notes
Target speaking time: 50 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
For Model I insert D0 t as the series damping parameter. Model II uses D(E)t. Model III uses the accumulated diffusion S, the initial energy Es and its Jacobian, with the same zero branch above the cooling front.
The reference uses 64 modes per coordinate and 256-point Gauss–Legendre quadrature, with convergence checks at 96 modes and 512 points. Its characteristic integral uses independent adaptive quadrature.
This branch is deliberately independent of the discrete Laplacian and Crank–Nicolson update. Matching full-grid and tensor solutions alone would not detect an error shared by both discretizations.


Sources
Report: cosmic_ray_report/sections/03_analytical.tex
Metadata and convergence checks: cosmic_rays/reference.py; python_implementation/results_current/results.json

## Original slide 19: Finite differences and Crank–Nicolson

Notes
Target speaking time: 5 seconds.
Begin with Models I and II, which contain diffusion only. Build their spatial matrix and time-stepping system before adding the cooling term in Model III.
Use the active roadmap column to locate the coordinate and time discretizations. The section ends with their symmetric composition and the meaning of stability.

Sources
Report section 4.

## Original slide 20: Models I and II: spatial finite differences

Notes
Target speaking time: 35 seconds.
The coefficient Dq is constant in space at a fixed energy. Model I uses the same coefficient at every energy, while Model II uses D evaluated at that energy node.
The centered second difference follows by adding the forward and backward Taylor expansions: odd derivatives cancel, leaving N double prime plus h squared times the fourth derivative divided by twelve and higher-order terms.
The prescribed zero endpoint values are eliminated. There are n interior points and n+1 intervals, so h equals one divided by n+1. Repeat the grid in all three spatial directions.

Sources
Report section 4.

## Original slide 21: From spatial grids to a density ODE

Notes
Target speaking time: 35 seconds.
The spatial matrix sums the three coordinate second differences. Each identity factor leaves the other coordinate indices unchanged. The later tensor section will change how these same products are stored.
Vectorization is indexing: list all energies at a spatial point before moving to the next spatial point. The complete vector has n cubed times m entries, although a tensor solver can represent it without materializing the full vector.
The diffusion matrix couples spatial neighbors at the same energy, with no transfer between energies. Models I and II contain no energy derivative and require no energy inflow condition. The shared grid stores m energy samples; the prescribed upper endpoint is excluded when cooling is introduced.
Time is continuous at this stage. The PDE has become a system of ordinary differential equations.

Sources
Report section 4.

## Original slide 22: Crank–Nicolson gives the diffusion solve

Notes
Target speaking time: 45 seconds.
Integrate the density ODE over a substep of length tau. Approximate the integral by the trapezoidal rule in time, averaging the old and new rates.
Collect the new density on the left. A and B are calculated from the grid, diffusion coefficient and substep length. Form the right-hand side from B times the current density, then solve for the new density.
The Dirichlet diffusion generator is symmetric negative definite. Consequently x transpose A x is the squared norm of x minus tau over two times x transpose L x, which is positive for nonzero x. This property later supports the DMRG quadratic minimization.
For smooth solutions on a fixed grid, CN has local time error of order tau cubed and global time error of order tau squared. The benchmarks are source-free.

Sources
Report section 4.

## Original slide 24: Model III: particle balance in energy

Notes
Target speaking time: 40 seconds.
Keep the diffusion construction and isolate the extra cooling term. Positive b gives motion toward lower energy. Density is particle population per unit energy.
Integrate the cooling PDE over one energy interval. The fundamental theorem gives inflow from the higher endpoint minus outflow through the lower endpoint.
Approximate density between nodes by a straight line. Its integral is the interval width times the average of the endpoint densities. This is trapezoidal quadrature in energy; time has not yet been discretized.
Summing the interval balances cancels all interior fluxes. With zero upper inflow, the total energy-interval population decreases through the lower boundary.

Sources
Report section 4.

## Added technical slide: Cooling as an energy matrix equation

Notes
Target speaking time: 45 seconds.
Every matrix row corresponds to one interval. M converts nodal density values into approximate interval populations; its two nonzero row entries are the half-width weights.
K converts density values into interval population rates. The negative diagonal is lower-end outflow and the positive upper entry is higher-end inflow.
Beta q means b evaluated at energy node q, avoiding confusion with the constant b zero in the quadratic loss law.
The upper node has N equal to zero at all times and every spatial point. It contributes no unknown column and no forcing term. The lower density is calculated, rather than prescribed.
Because the grid is fixed, differentiating the population relation gives M times the density derivative equals K times density. No time-step factor has appeared.

Sources
Report section 4.

## Added technical slide: The cooling generator on the complete grid

Notes
Target speaking time: 30 seconds.
All interval widths are positive, so the upper-triangular population matrix M is invertible. The energy cooling generator C equals M inverse times K.
This inverse is an algebraic definition of the generator. Implementation can retain M and K and use the simpler bidiagonal time-stepping matrices instead.
Cooling acts independently at each spatial point because b depends only on energy. The complete generator is identity in space tensor-product the energy generator.
The generator is generally nonsymmetric and may have entries beyond its first upper diagonal. The positive-definite diffusion argument must therefore remain attached to the diffusion subproblem.

Sources
Report section 4.

## Added technical slide: Crank–Nicolson gives the cooling solve

Notes
Target speaking time: 45 seconds.
Apply the same old/new rate average to the interval-balance equation. Rearrange without introducing additional row-normalization coefficients.
Use the unscaled convention throughout these slides: A cooling equals M minus tau over two times K, and B cooling equals M plus tau over two times K.
The implementation divides each row by its interval half-width to obtain the equivalent one-plus-Cq and one-minus-Uq coefficients. This scaling is optional algebra and leaves the solution unchanged.
Both matrices are upper bidiagonal. Form f from B times the old density. The diagonal of A is half the sum of the positive interval width and tau beta q, so backward substitution is well defined.
Start from the prescribed zero upper boundary and determine successively lower-energy values. Apply the same operation at every spatial point.

Sources
Report section 4.

## Original slide 25: One symmetric diffusion–cooling step

Notes
Target speaking time: 40 seconds.
A diffusion half-step uses tau equal to half dt, hence A diffusion equals identity minus dt over four times the diffusion generator. The cooling step uses the full duration dt.
Each arrow is a separate linear solve using the state produced by the previous arrow. The cooling vector represents the energy line at each spatial location.
The composition advances one physical dt. Diffusion acts for a total dt and cooling for dt; their durations represent concurrent physical processes.
Models I and II skip the identity cooling stage and retain both diffusion half-steps. Two CN half-steps are generally not identical to one CN full-step.
In the following tensor section, A diffusion without a duration argument denotes the half-step matrix A diffusion evaluated at dt over two. All backends use the same sequence.

Sources
Report section 4.

## Added technical slide: Why the symmetric order matters

Notes
Target speaking time: 35 seconds.
Cooling changes energy, and energy changes the spatial diffusion coefficient. Their generators generally do not commute, so one full operation followed by the other introduces an ordering error.
A one-sided composition has a local splitting error of order dt squared. The symmetric Strang product matches the combined exponential through terms of order dt squared, leaving a local error of order dt cubed.
Replacing each exact subflow by a second-order CN approximation retains global second-order consistency at a fixed grid for smooth, boundary-compatible data.
This is a consistency statement. Separate time refinement is needed to demonstrate the observed temporal order of the implemented full calculation.

Sources
Report section 4.

## Original slide 23: Stability, accuracy and the time step

Notes
Target speaking time: 40 seconds.
Stability concerns how the numerical update amplifies perturbations. For a diffusion eigenmode the ODE is a prime equals minus mu a, and CN gives the displayed rational amplification factor.
The factor has magnitude at most one for every positive substep duration. For the symmetric diffusion generator, orthogonal modes make this an Euclidean-norm contraction statement for the diffusion update.
When mu tau exceeds two, the factor becomes negative. A stable update can therefore show sign oscillations and can still be inaccurate. A negative modal coefficient does not by itself prove that the total density is negative.
The magnitude approaches one for very stiff modes at large tau, so unconditional diffusion stability does not justify arbitrarily large time steps.
The full split cooling evolution needs its own particle-balance, accuracy and positivity checks. All benchmark runs fix dt at .01 while refining space and energy together, so those curves do not isolate temporal order.

Sources
Report section 4.

## Solver-section transition

Target speaking time: 5 seconds.
Explain full-grid, TT/Kronecker, TT/MPO and QTT/MPO in separate blocks.

## The two solves inside every symmetric step

Notes

- Target speaking time: 35 seconds.
- Begin with only the symmetric step assumed known: diffusion for half dt, cooling for dt, then diffusion for half dt. The current density is known and each substep produces the next density.
- The global density vector contains n cubed times m unknown values. A diffusion half-step uses the dt over four coefficient. The cooling matrices use the unscaled M minus or plus dt over two times K convention.
- All four methods approximate the same discrete evolution. The following blocks explain storage, right-hand-side formation, the solve itself, and the cooling update separately for each method.

Sources

- cosmic_ray_report/sections/05_tensor_train.tex.
- cosmic_ray_report/sections/04_finite_difference.tex.
- python_implementation/cosmic_rays/solvers.py.

## Full grid: store the density and assemble the blocks

Notes

- Target speaking time: 40 seconds.
- Full grid means storing every density sample, even though the operator and its factors are sparse. There are n cubed spatial samples at each of m energies.
- Diffusion never changes the energy index. At each energy, collect the spatial values into a vector and solve a spatial system with that energy coefficient. This block decomposition follows from L diffusion equals L spatial tensor-product D energy.
- The implementation assembles and factors matrices of size n cubed for each distinct diffusion coefficient. It does not factor one monolithic matrix of size n cubed times m.
- The sparse matrix has entries only where the finite-difference grid connects spatial neighbors. Factorizations can have additional fill entries and cost more memory than the original grid.

Sources

- python_implementation/cosmic_rays/operators.py.
- cosmic_ray_report/sections/05_tensor_train.tex.

## Full grid: LU for both diffusion half-steps

Notes

- Target speaking time: 35 seconds.
- Keep this main slide focused on the algorithm: form the right-hand side, solve the diffusion system with LU, cool the state, then form a new right-hand side and reuse the same LU factors for the second diffusion half-step.
- The displayed A equals LU notation suppresses sparse row and column permutations for clarity. The precise P A Q equals LU factorization and its triangular solves are in the linked backup slides.
- The grid, time step and sampled diffusion coefficients are fixed. Cache the factors throughout the evolution. Model I shares one factorization across all energies; Models II and III cache one per distinct coefficient.

Sources

- python_implementation/cosmic_rays/operators.py, FullStepper.

## Full grid: solve the cooling system directly

Notes

- Target speaking time: 40 seconds.
- At each fixed spatial point, collect the current energy values and form f cooling equals B cooling times the current energy vector.
- The displayed matrix is upper bidiagonal: only its diagonal and first upper diagonal can be nonzero. It is therefore already upper triangular and requires no preliminary LU decomposition.
- Start from the known zero upper boundary and determine the highest unknown energy value, then successively lower energies. Alpha is positive, so the divisions are well defined.
- A cooling and B cooling use the unscaled interval convention from the preceding discretization section. The implementation applies an equivalent row scaling.
- Once all energy lines have been updated, perform the second diffusion half-step with the existing LU factors. Models I and II skip cooling. The backup backward-substitution slide explains the shared triangular-solve principle.

Sources

- python_implementation/cosmic_rays/operators.py.
- cosmic_ray_report/sections/04_finite_difference.tex.

## TT/Kronecker: store four density cores

Notes

- Target speaking time: 45 seconds.
- A tensor here is an array with several indices. A tensor train factors the density array into four smaller arrays, one for each physical coordinate.
- Each core has a left bond, physical index and right bond. Fixing its physical index selects a small matrix; multiplying the four selected matrices returns a scalar density value. Bond indices are summed.
- A product of four coordinate functions gives a rank-one train directly. A sum of products gives a sum of trains, followed by SVD rounding. Initial cores are constructed from the prescribed functions without forming a large full array.
- Core entries are algebraic factors and can be signed. They are not individual particle populations. Only their contraction represents the sampled density.

Sources

- cosmic_ray_report/sections/05_tensor_train.tex.
- python_implementation/cosmic_rays/tensor_train.py.
- python_implementation/cosmic_rays/model.py.

## TT/Kronecker: keep coordinate operators separate

Notes

- Target speaking time: 40 seconds.
- Kronecker products specify which coordinate receives each matrix. The x term applies Lx in x, leaves y and z unchanged and multiplies the energy coordinate by the sampled diffusion coefficient.
- The complete CN matrix has an identity term plus three diffusion products. The left matrix uses negative a and the right matrix positive a, with a equal to dt over four.
- In the code, each term is a list of four coordinate matrices, and the operator is a list of such terms. These matrices are separate from the four state cores.
- The number of Kronecker terms is not a state TT rank and does not bound the rank of the solution of the inverse problem.

Sources

- python_implementation/cosmic_rays/solvers.py.
- cosmic_ray_report/sections/05_tensor_train.tex.

## TT/Kronecker: form the right-hand side in TT form

Notes

- Target speaking time: 40 seconds.
- The right-hand side is B applied to the current train. For one coordinate product, multiply each coordinate factor into the physical index of its matching density core.
- For the x diffusion product, apply Lx to the x core and multiply the energy core by D(Eq); the identity factors leave the other cores unchanged.
- Add the original train and the three diffusion-product trains with coefficient a. TT addition concatenates or block-combines internal bonds, so the intermediate ranks can grow.
- The implementation keeps this exact constructed right-hand-side train during the diffusion solve and residual evaluation. It does not silently round it to match the unknown state ranks.

Sources

- python_implementation/cosmic_rays/tensor_train.py.
- python_implementation/cosmic_rays/solvers.py.

## TT/Kronecker: solve for the new density

Notes

- Target speaking time: 30 seconds.
- The density, right-hand side and output are vectors represented by four-core TTs. The matrix is stored as four Kronecker-product terms.
- DMRG solves this system directly in TT form. In the main talk, state its role and proceed to cooling. The derivation, local solves and rank updates are preserved in backup.
- The result represents the first diffusion half-step, not the entire physical time step.

Sources

- python_implementation/cosmic_rays/solvers.py.
- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.

## TT/Kronecker: cool the energy core and finish

Notes

- Target speaking time: 40 seconds.
- The full energy core is an r3 by m by one array. Fixing its left bond gamma selects an m-entry energy vector h gamma. Fixing an energy index instead selects an r3 by one matrix slice.
- Apply the same energy matrices to each of these r3 vectors and solve by backward substitution. These vectors are algebraic factors, not individual spatial spectra.
- Linearity lets the same cooling map act on these factors while the spatial cores remain fixed. This exactly represents the energy-only update before floating-point error.
- Then form the next TT diffusion right-hand side and solve using DMRG. Detailed DMRG mechanics are in backup.

Sources

- python_implementation/cosmic_rays/solvers.py.
- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.

## TT/MPO: represent both density and operator

Notes

- Target speaking time: 40 seconds.
- Restart the method description from the known diffusion system. The current and unknown densities are still four-core TT states.
- An MPO is a TT representation of a matrix. Each coordinate core has an output physical index and an input physical index, together with two operator bonds.
- Fixing the physical input and output indices turns the MPO cores into small matrices whose product gives one global operator entry.
- State bonds connect density cores and operator bonds connect operator cores. They are separate ranks and generally have different sizes.

Sources

- python_implementation/cosmic_rays/mpo.py.
- cosmic_ray_report/sections/05_tensor_train.tex.

## TT/MPO: build the two diffusion operators

Notes

- Target speaking time: 50 seconds.
- The displayed block cores encode the identity and three spatial diffusion products through a two-state operator bond.
- Multiplying the first three block cores yields an identity branch and a branch containing the sum of the coordinate K operators. The final energy core closes these branches with identity energy and D energy respectively.
- The negative coefficient in K gives A diffusion. Reversing it gives B diffusion. This ordinary MPO representation is exact for the stated matrices.
- The code stores operator bonds of size two. For constant diffusion, the minimal operator rank at the energy-coordinate boundary can be reduced to one; the stored bond-two construction is still valid.
- Operator bond size two does not imply that the evolving density has TT rank two.

Sources

- python_implementation/cosmic_rays/mpo.py.
- cosmic_ray_report/sections/05_tensor_train.tex.

## TT/MPO: form the right-hand side by contraction

Notes

- Target speaking time: 40 seconds.
- Apply the B MPO to the current density train by contracting the input physical index at every coordinate.
- The remaining operator output index becomes the new state physical index. Pair the left operator and state bonds, and pair the right operator and state bonds.
- The result is the known right-hand-side TT. Its intermediate bond dimension is the product of the operator and input-state bond dimensions; the ordinary bond-two operator can therefore double those state bond sizes before any compression.
- This contraction applies the full operator in factorized form. It does not reconstruct a global matrix or density array.

Sources

- python_implementation/cosmic_rays/mpo.py.

## TT/MPO: solve for the new density

Notes

- Target speaking time: 30 seconds.
- The unknown and known right-hand side remain ordinary TT states. Only the matrix representation changes from a list of Kronecker products to an MPO.
- Supply the A MPO and the TT right-hand side to DMRG. Keep the output density in four cores. Explain the operator format here and leave the DMRG mechanics for backup.

Sources

- python_implementation/cosmic_rays/solvers.py.
- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.

## TT/MPO: cool the energy core and finish

Notes

- Target speaking time: 30 seconds.
- TT MPO and TT Kronecker use the same four-core density representation and exactly the same energy-core cooling solve.
- The h gamma objects are m-entry vectors extracted by fixing the energy cores left bond. A cooling and B cooling are m by m matrices. Backward substitution updates each vector.
- After cooling, apply the B diffusion MPO to the TT state, then solve with the A diffusion MPO using DMRG for the second half-step.

Sources

- python_implementation/cosmic_rays/solvers.py.
- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.

## QTT/MPO: split coordinate indices into bits

Notes

- Target speaking time: 40 seconds.
- QTT means quantized tensor train. It represents the same sampled density after binary reshaping of its coordinate indices.
- The physical grid-node ordering is preserved. Use the binary encoding of zero-based storage indices, from most to least significant bit within each coordinate.
- Construct the initial four-core TT from the separated initial functions, then split its physical cores by SVD. The implementation never computes a full-grid time evolution and compresses it afterward.
- At n=128 and m=512 there are thirty binary cores. Each state core has physical size two, although its left and right bond dimensions can be much larger.

Sources

- python_implementation/cosmic_rays/qtt.py.
- python_implementation/cosmic_rays/solvers.py.
- cosmic_ray_report/sections/05_tensor_train.tex.

## QTT/MPO: quantize the operators and form the RHS

Notes

- Target speaking time: 40 seconds.
- Begin with the ordinary MPOs for the same A and B diffusion matrices. Split both the input and output coordinate indices into bits.
- Pair corresponding output and input bits before the SVD. Each paired mode has size four, and the resulting binary MPO core is reshaped to left bond by two outputs by two inputs by right bond.
- The operator quantization uses local relative tolerance 1e-13. The mathematical target is unchanged; the numerical operator has a controlled approximation from SVD truncation.
- Apply the binary B MPO to the current binary TT state using the same input-index contraction as the ordinary MPO method. This produces the binary right-hand-side train.
- Additional cuts inside each coordinate can require operator bonds larger than the ordinary MPO bond dimension of two.

Sources

- python_implementation/cosmic_rays/qtt.py.
- python_implementation/cosmic_rays/solvers.py.

## QTT/MPO: solve for the new binary density

Notes

- Target speaking time: 30 seconds.
- A QTT state represents the same density vector using binary physical indices. A binary MPO represents the matrix using paired output and input bits.
- DMRG solves the same diffusion system in that representation. The main route does not derive local equations or describe sweeps.
- The tradeoff is smaller physical dimensions against more cores and possibly larger ranks. The stored ranks measure different cuts from ordinary TT.

Sources

- python_implementation/cosmic_rays/solvers.py.
- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.

## QTT/MPO: build the energy cooling matrix

Notes

- Target speaking time: 40 seconds.
- T cooling is an ordinary m by m matrix before quantization. Its jth column is the cooled output for the jth algebraic basis input.
- Solve A cooling times column j of T cooling equals column j of B cooling by backward substitution, for all j. The zero upper inflow is already incorporated in the matrices. No explicit matrix inverse is computed.
- The matrix is a finite-time map and differs from the instantaneous generator C energy. Construct it once because the time step and cooling coefficients are fixed.
- The implementation constructs this full energy matrix during setup before splitting it into a binary MPO, so setup has quadratic energy storage.

Sources

- python_implementation/cosmic_rays/solvers.py.
- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.

## QTT/MPO: cool all energy bits and finish

Notes

- Target speaking time: 40 seconds.
- The matrix T cooling is now stored as a binary MPO, also called a QTT matrix. The input density is a QTT state, not a matrix.
- All energy bits together represent the energy vectors. Contract each operator input bit with the corresponding state bit to obtain updated state cores. Operator bonds connect these contractions and encode coupling among the bits.
- This applies T cooling to the represented vector without reconstructing that vector or flattening the core parameters. Spatial identity factors preserve the spatial coordinates.
- Combine operator and state bonds during application, then round the resulting train. Rounding compresses the representation after the cooling update.
- Finish with the second diffusion solve using DMRG. Models I and II have no cooling step.

Sources

- python_implementation/cosmic_rays/solvers.py.
- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.

## State ranks determine the density storage

Notes

- Target speaking time: 40 seconds.
- Exact minimal ordinary TT ranks equal the matrix ranks of the three coordinate unfoldings. Stored core dimensions and approximation ranks at a chosen tolerance are separate quantities.
- Count the entries in the four cores to obtain the displayed storage formula. Multiply by eight bytes for the float64 density footprint. This excludes operators and solver workspaces.
- For the single spatial sine mode, all time-dependent energy behavior fits into the last core, so exact ordinary ranks remain one in all models.
- The specified three-mode state has two distinct x factors and three independent xy and energy combinations, giving exact ranks (2,3,3) on the project grids. The discrete modal subspaces are invariant.
- Localized initial data have rank one. Continuous constant-diffusion evolution stays separated, but discrete CN rational functions of sums of spatial eigenvalues can create spatial coupling. Model I keeps exact space-versus-energy rank one.

Sources

- cosmic_ray_report/sections/05_tensor_train.tex.
- python_implementation/rank_audit/README.txt.



## Original slide 37: A matched experiment and error measure

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
For each model and initial state there are three full-grid configurations plus six grids for each of three tensor solvers: 9 times 21 gives 189. Every configuration runs in a fresh process with one numerical-library thread.
The error norm uses uniform spatial volume weights and trapezoidal energy weights. The prescribed upper-energy endpoint contributes zero. The relative ratio avoids pointwise division by density near zero boundaries.
Runtime counts setup and evolution, excluding imports, reference evaluation, reconstruction and plotting. Density bytes count final state entries only. Process peak memory includes libraries, operators and workspaces and is measured immediately after evolution, before diagnostics.
Timings are single runs. Fine-grid full-LU timings are absent, not extrapolated.


Sources
Report: cosmic_ray_report/sections/06_results.tex
python_implementation/results_current/results.json, metadata and all 189 samples.

## Original slide 38: Results across models and profiles

Notes
Target speaking time: 5 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Transition to results across models and profiles. The active colored column identifies the current work; gray columns keep the surrounding workflow visible.


Sources
Project report sections 1–7. Flowchart is an editable synthesis of the project, adapted in visual structure from the supplied workflow reference.

## Added results overview: What the benchmarks compare

Notes
Target speaking time: 40 seconds.
Compare all nine combinations of Models I, II and III with single-mode, multimode and localized initial density profiles.
The five benchmarks are weighted continuous-reference accuracy, setup/evolution runtime, final density storage, largest retained state rank, and peak resident process memory.
The four methods are full-grid LU, TT/Kronecker, TT/MPO and QTT/MPO. Full-grid measurements stop at n=16 and tensor measurements extend to n=128, with m=4n.
Five title-only divider frames introduce Accuracy, Runtime, Density storage, Stored ranks and Process memory. Allow about three seconds for each divider.

Sources
Report section 6 and the 189 configurations in results_current/results.json.

## Original slide 39: Accuracy: single mode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
ACCURACY / Single mode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Error uses the independent continuous reference. The vertical coordinate is log10 of percentage error. A value of −2 means .01 percent. Equal horizontal spacing doubles n, so the horizontal scale is logarithmic in spatial count. The method curves coincide to the plotted precision.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=single, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(error in %). Display transformations preserve the source values in the stated units.

## Original slide 40: Accuracy: multimode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
ACCURACY / Multimode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Error uses the independent continuous reference. The vertical coordinate is log10 of percentage error. A value of −2 means .01 percent. Equal horizontal spacing doubles n, so the horizontal scale is logarithmic in spatial count. The method curves coincide to the plotted precision.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=multimode, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(error in %). Display transformations preserve the source values in the stated units.

## Original slide 41: Accuracy: localized

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
ACCURACY / Localized. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Error uses the independent continuous reference. The vertical coordinate is log10 of percentage error. A value of −2 means .01 percent. Equal horizontal spacing doubles n, so the horizontal scale is logarithmic in spatial count. The method curves coincide to the plotted precision.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=localized, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(error in %). Display transformations preserve the source values in the stated units.

## Original slide 42: Runtime: single mode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
RUNTIME / Single mode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Runtime includes setup and evolution. The vertical scale is log10 seconds: −1 is .1 seconds, zero is one second, and one is ten seconds. Compare rankings at the same grid. Full-grid LU stops at n=16. Each point is one run, so interpret large differences rather than small timing noise.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=single, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(seconds). Display transformations preserve the source values in the stated units.

## Original slide 43: Runtime: multimode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
RUNTIME / Multimode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Runtime includes setup and evolution. The vertical scale is log10 seconds: −1 is .1 seconds, zero is one second, and one is ten seconds. Compare rankings at the same grid. Full-grid LU stops at n=16. Each point is one run, so interpret large differences rather than small timing noise.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=multimode, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(seconds). Display transformations preserve the source values in the stated units.

## Original slide 44: Runtime: localized

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
RUNTIME / Localized. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Runtime includes setup and evolution. The vertical scale is log10 seconds: −1 is .1 seconds, zero is one second, and one is ten seconds. Compare rankings at the same grid. Full-grid LU stops at n=16. Each point is one run, so interpret large differences rather than small timing noise.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=localized, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(seconds). Display transformations preserve the source values in the stated units.

## Original slide 45: Density storage: single mode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
DENSITY STORAGE / Single mode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
These curves count final density entries, multiplied by eight bytes. The displayed vertical coordinate is log10 KiB. It excludes operators, imported libraries, solver workspaces and diagnostics. Equal ordinary TT/Kronecker and TT/MPO curves reflect equal final state ranks.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=single, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(KiB). Display transformations preserve the source values in the stated units.

## Original slide 46: Density storage: multimode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
DENSITY STORAGE / Multimode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
These curves count final density entries, multiplied by eight bytes. The displayed vertical coordinate is log10 KiB. It excludes operators, imported libraries, solver workspaces and diagnostics. Equal ordinary TT/Kronecker and TT/MPO curves reflect equal final state ranks.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=multimode, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(KiB). Display transformations preserve the source values in the stated units.

## Original slide 47: Density storage: localized

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
DENSITY STORAGE / Localized. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
These curves count final density entries, multiplied by eight bytes. The displayed vertical coordinate is log10 KiB. It excludes operators, imported libraries, solver workspaces and diagnostics. Equal ordinary TT/Kronecker and TT/MPO curves reflect equal final state ranks.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=localized, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: log₁₀(KiB). Display transformations preserve the source values in the stated units.

## Original slide 48: Stored ranks: single mode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
STORED RANKS / Single mode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
The plot reports the largest retained final state rank. Full arrays have no stored TT core dimensions and therefore no curve. Ordinary TT and TT/MPO are state representations with the same coordinate cuts. QTT adds cuts within coordinates, so a larger maximum need not imply worse compression in a comparable representation.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=single, models=1,2,3, methods=tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: max(final state ranks). Display transformations preserve the source values in the stated units.

## Original slide 49: Stored ranks: multimode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
STORED RANKS / Multimode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
The plot reports the largest retained final state rank. Full arrays have no stored TT core dimensions and therefore no curve. Ordinary TT and TT/MPO are state representations with the same coordinate cuts. QTT adds cuts within coordinates, so a larger maximum need not imply worse compression in a comparable representation.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=multimode, models=1,2,3, methods=tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: max(final state ranks). Display transformations preserve the source values in the stated units.

## Original slide 50: Stored ranks: localized

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
STORED RANKS / Localized. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
The plot reports the largest retained final state rank. Full arrays have no stored TT core dimensions and therefore no curve. Ordinary TT and TT/MPO are state representations with the same coordinate cuts. QTT adds cuts within coordinates, so a larger maximum need not imply worse compression in a comparable representation.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=localized, models=1,2,3, methods=tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: max(final state ranks). Display transformations preserve the source values in the stated units.

## Original slide 51: Process memory: single mode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
PROCESS MEMORY / Single mode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Memory is measured after evolution and before reconstruction or analytical reference evaluation. The vertical scale is linear MiB and is common across all three models. The imported-library and allocator baseline can dominate coarse-grid peaks. A high-water mark need not increase monotonically.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=single, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: MiB. Display transformations preserve the source values in the stated units.

## Original slide 52: Process memory: multimode

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
PROCESS MEMORY / Multimode. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Memory is measured after evolution and before reconstruction or analytical reference evaluation. The vertical scale is linear MiB and is common across all three models. The imported-library and allocator baseline can dominate coarse-grid peaks. A high-water mark need not increase monotonically.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=multimode, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: MiB. Display transformations preserve the source values in the stated units.

## Original slide 53: Process memory: localized

Notes
Target speaking time: 12 seconds. Read the plot first, then explain the comparison on the following slide.
PROCESS MEMORY / Localized. Read across Models I, II and III, then compare with the adjacent initial-profile slides.
Memory is measured after evolution and before reconstruction or analytical reference evaluation. The vertical scale is linear MiB and is common across all three models. The imported-library and allocator baseline can dominate coarse-grid peaks. A high-water mark need not increase monotonically.
All panels on this slide share the same vertical limits. Full-grid values beyond n=16 are absent and appear as gaps, not extrapolated zero values. Distinct marker shapes and nested marker sizes keep coincident curves visible.


Sources
Report section 6.
python_implementation/results_current/results.json; case=localized, models=1,2,3, methods=full,tt,mpo,qtt, n=4,8,16,32,64,128.
Native chart y data: MiB. Display transformations preserve the source values in the stated units.

## Backup: Original slide 54: Localized Model III: refinement values

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
This is the detailed refinement table formerly kept in backup. Error shows the TT/MPO continuous-reference result, with the other representations agreeing to the displayed accuracy.
The source-free problem uses T=.2, dt=.01 and m=4n at every row. State storage excludes process overhead. The runtime crossover appears only on the finest grid in this case.
At n=128 the error is .0155 percent for both formats. QTT takes 14.294 seconds versus 28.573 seconds for TT/MPO, but uses 202.47 KiB rather than 180 KiB for the final state.


Sources
Report: cosmic_ray_report/sections/06_results.tex
python_implementation/results_current/results.json; localized Model III, TT/MPO and QTT, all six n.

## Backup: Original slide 55: Where QTT becomes faster

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Read down the two runtime columns. Ordinary TT/MPO wins for every single-mode and multimode case. It also wins for localized Model I. The QTT crossover occurs only for localized Models II and III on the finest grid.
For localized Model III, QTT is about twice as fast as TT/MPO: 14.294 versus 28.573 seconds. Yet final density storage is 202.47 KiB in QTT versus 180 KiB in ordinary TT. A smaller final state therefore does not explain this runtime result.
The outcome is consistent with a trade between smaller binary local dimensions, more cores and larger ranks. It characterizes these implementations and structured examples. The data do not establish a universal method ranking or a statistically precise speedup.


Sources
Report: cosmic_ray_report/sections/06_results.tex
python_implementation/results_current/results.json, all n=128 configurations.

## Backup: Original slide 56: An independent audit of the ranks

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
The independent audit evolves sine-basis coefficients using the same discrete CN multipliers and energy recurrence, without the DMRG algorithm. Modal references use invariant subspaces. Fine localized references compare converged coordinate expansions.
A globally rounded approximation is constructive evidence of achievable ranks at a chosen tolerance, not a proof of mathematically minimal ranks.
The saved localized QTT output has maximum rank 48. Rounding at a global relative 1e-9 budget gives maximum rank 32, while the state agrees with the independent discrete reference to about 5.65e-11 relative Frobenius error.
A diffusion half-step multiplies localized sine coefficients by a rational function of the sum of spatial eigenvalues. That multiplier does not factor across coordinates, so discrete CN can create spatial coupling even in localized Model I. Its space-versus-energy rank still remains one.


Sources
python_implementation/rank_audit/README.txt
python_implementation/rank_audit/ranks.json
python_implementation/rank_audit/qtt_spot_check.json
python_implementation/audit_ranks.py

## Original slide 57: Physical interpretation in the lab

Notes
Target speaking time: 10 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Open the linked lab. The demonstration extends to T=5 on n=32,m=128 with the same TT time step. The measured benchmarks still end at T=.2.
Ask the audience to predict which model spreads a high-energy cohort fastest and which changes its energy.


Sources
README.rst, numerical and visualization scope
https://begade.github.io/cosmic-ray-propagation/

## Original slide 58: Spatial diffusion and energy losses

Notes
Target speaking time: 65 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Compare columns within one energy row: initial, Model I, Model II, Model III. Each row shares a color scale for E cubed times density, while the two rows have different scales.
The higher-energy Model II profile broadens more than Model I because D(E) increases with energy. Model III also changes which particles occupy the observed energy slice through cooling.
A fixed-energy heatmap samples a location in energy space, not a fixed tagged cohort. At T=.2 the continuous upper-energy front lies at 8.333333. The TT field above that front can contain small discretization effects rather than physical inflow.


Sources
Report: cosmic_ray_report/sections/06_results.tex
Supplied spatial_maps.png. Figure rows E=2.02 and 4.96, z=.606.

## Original slide 59: Line slices and energy spectra

Notes
Target speaking time: 70 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
The top panels show spatial line profiles through the sampled observer coordinates. The lower-left panel shows the local observer spectrum and the lower-right panel integrates density across the entire spatial box.
A decline at a local observer can result from spatial redistribution as well as escape. Spatial integration removes the particular observer-location effect, but particles can still leave the box or move across the finite energy boundaries.
E cubed is a plotting weight that cancels the leading initial power-law slope. It does not redefine the density or particle balance. In Model III, cooling changes the energy distribution in addition to diffusion.
These are the complete four panels of the report physical_slices figure, rebuilt as vector figures from the same n=32,m=128 arrays. The plotting script and data are included in this Beamer project.


Sources
Report: cosmic_ray_report/sections/06_results.tex
Native plot data: output/presentation/assets/physical-plot-data-v2.json, extracted from results_current/localized_model1.npy through model3.npy and the stated initial formula.

## Original slide 60: Explore the Cosmic-ray Propagation Lab

Notes
Target speaking time: 120 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Use about two minutes for an interactive demonstration. Start with localized data, select the highest initial energy cohort, and predict the model ordering before pressing play. Keep the camera synchronized.
In the 3D particle view, the selected cohort is defined by initial energy while the particle color follows current energy. Compare faster spreading in Model II and changing energy in Model III.
Switch to heatmaps, which are TT density slices at fixed observed energies, and then to the TT integrated spectrum. Change the initial profile to single or multimode if time permits, relating simpler spatial structure to the small ordinary ranks.
The screenshot was captured from the verified public lab at t=1. The visualization uses independent stochastic tracers initialized from the TT density. It is not a set of trajectories reconstructed from density cores.


Sources
https://begade.github.io/cosmic-ray-propagation/
README.rst and docs/index.html, display meaning and dataset scope.

## Original slide 61: Tagged particles, density and mass loss

Notes
Target speaking time: 75 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
The diffusion stochastic differential equation has coefficient sqrt(2D) because its density generator is D times the Laplacian. Energy follows the deterministic cooling law. Spatial boundaries absorb particles.
The particles are an independent Monte Carlo illustration initialized from the TT density. Equal sample counts per initial energy band improve visibility, but the bands carry different physical weights. Counting colored dots does not give physical mass.
The two mass rows in the app have different domains. TT mass covers the box and energies [1,10], so it decreases through spatial escape or cooling below one. The particle estimate includes all energies and only removes particles at spatial escape. Below E=1 the coefficient laws are extrapolated for visualization.
A fixed observed-energy slice may gain or lose density as particles enter or leave that energy. That should not be confused with the evolution of a fixed initially tagged cohort.


Sources
README.rst, What the displays mean
docs/index.html, equations and assumptions
cosmic_rays/tracers.py and animation.py

## Original slide 62: Main conclusions

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Return to the opening question. We can store these densities using far fewer numbers while solving the same discrete transport system to essentially the same PDE error.
The runtime conclusion is conditional. Ordinary TT/MPO remains faster for the modal cases, and QTT wins only on the finest localized Models II and III. Smaller state storage alone does not predict the fastest solver.
Analytical references, a common discretization and an independent rank audit are essential to interpreting the agreement. These examples demonstrate a method under controlled assumptions rather than a calibrated Galactic prediction.


Sources
Report: cosmic_ray_report/sections/06_results.tex
python_implementation/results_current/results.json

## Original slide 63: Further directions

Notes
Target speaking time: 45 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
A physical application needs dimensional scales, a particle species, an injection spectrum and a Galactic source population. Several sources or a disk distribution would test compression beyond the current simple products.
Winds and reacceleration introduce new operators and boundary conditions. Spatially varying coefficients can change both operator and solution ranks.
For numerical verification, isolate time refinement, repeat performance measurements and test source handling with manufactured solutions. A sine spectral method would be a new discretization, distinct from the continuous sine series already used as a reference.
The lab can support interpretation of these extensions, but a more elaborate animation is not evidence of broader solver performance.


Sources
Report: cosmic_ray_report/sections/07_future.tex

## Original slide 64: References

Notes
Target speaking time: 0 seconds. Expanded technical talk, 35–45 minutes including the lab demonstration.
Reference slide for discussion. Direct source citations and calculation details appear in the native notes of the relevant slides.
The added Kazeev and Khoromskij paper covers explicit TT/QTT representations of the discrete Laplace operator and QTT representations of its one-dimensional inverse.


Sources
cosmic_ray_report/refs.bib
python_implementation/results_current/results.json
python_implementation/rank_audit/README.txt
Khoromskij, O(d log N)-Quantics Approximation, MPI MIS preprint 55/2009, cited in the report.
https://github.com/BegadE/cosmic-ray-propagation
https://begade.github.io/cosmic-ray-propagation/

Added reference: V. A. Kazeev and B. N. Khoromskij (2012), “Low-Rank Explicit QTT Representation of the Laplace Operator and Its Inverse,” SIAM Journal on Matrix Analysis and Applications 33(3), 742–758. DOI: https://doi.org/10.1137/100820479. Verified against the first page of the user-supplied Laplace MPO.pdf.

## Backup: Change of density coordinate from momentum to energy

Preserve particle number with psi dp = N dE, giving N = psi dp/dE.
For kinetic energy E = sqrt(p^2 c^2 + m_s^2 c^4) - m_s c^2, dp/dE = (E + m_s c^2)/(p c^2).
Multiply the momentum conservation equation by dp/dE and use dot p psi = -bN to obtain partial_t N = partial_E(bN).

Sources
Report section 2, changing from momentum to energy.

## Backup: LU decomposition of the diffusion matrix

Sparse LU uses P A Q = L U. Set z = Q^T u, solve L y = P f and U z = y, then recover u = Q z. The main slide omits permutations for readability.

## Backup: LU solve, forward substitution

Solve the lower-triangular system from its first row downward. Each row introduces one unknown because all earlier values have already been found.

## Backup: LU solve, backward substitution

Solve the upper-triangular system from its last row upward, then restore the original ordering. Cooling already has this triangular structure and uses backward substitution directly.


## Backup: DMRG walkthroughs

The following explanations are outside the main speaking route.

## Backup: DMRG: select and merge two TT cores

Notes

- Target speaking time: 45 seconds.
- The unknown is the next density, represented by cores. Initialize them from the current density and improve the cores rather than factorizing a global matrix.
- Hold the x and energy cores fixed and merge the y and z cores by summing their shared bond. The resulting array has indices left bond, y, z and right bond.
- With the surrounding cores fixed, the full density is a linear function of the merged entries. F is the frame mapping the local pair vector into the complete density vector.
- F is a mathematical representation. The implementation uses contractions with the fixed cores instead of building this enormous frame explicitly.
- Use QR factorizations to put the fixed cores into orthogonal form. This changes their factorization without changing the represented state, and makes the frame columns orthonormal.

Sources

- cosmic_ray_report/sections/05_tensor_train.tex.
- python_implementation/cosmic_rays/tensor_train.py.

## Backup: DMRG: derive the projected linear system

Notes

- Target speaking time: 50 seconds.
- The symmetric positive-definite diffusion matrix defines a strictly convex full-space quadratic. Differentiation shows that its stationary point solves A u equals f.
- Substitute u equals F y and differentiate with respect to the merged pair y. The reduced system is F transpose A F times y equals F transpose f.
- An orthonormal frame has independent columns. For nonzero y, y transpose F transpose A F y equals F y transpose A F y and is positive, so the reduced diffusion matrix is positive definite.
- Each fixed-pair problem has a unique local optimum. The full parameterization by all TT cores is nonlinear; local well-posedness does not guarantee convergence of an arbitrary sequence of truncated sweeps.

Sources

- cosmic_ray_report/sections/05_tensor_train.tex.
- cosmic_ray_report/refs.bib.

## Backup: DMRG with Kronecker operator terms

Notes

- Target speaking time: 40 seconds.
- Contraction means multiplying tensors and summing indices shared by them. Everything outside the free pair can be reduced to two small environments for each product term.
- For the active y,z pair, the left environment contracts the fixed x core with its coordinate matrix. The right environment contracts the fixed energy core with its coordinate matrix.
- The local operator is a sum of Kronecker products of the left environment, two active coordinate factors and right environment. Project the right-hand-side train using the fixed surrounding cores as well.
- At most 512 local unknowns, the code assembles this local matrix and uses a dense solve. For larger systems, preconditioned conjugate gradients iteratively improves the pair using local operator-vector products and a diagonal preconditioner, without assembling the larger local matrix.
- The local linear solver is nested inside DMRG: it solves one projected system, while DMRG moves the active pair through the train.

Sources

- python_implementation/cosmic_rays/tensor_train.py.

## Backup: DMRG: split the pair and check convergence

Notes

- Target speaking time: 45 seconds.
- The solved merged pair may need a different shared rank. Reshape it as a matrix, apply singular value decomposition and retain enough singular values to meet the local truncation rule subject to the rank cap.
- For a forward sweep, reshape U into the left core and Sigma V transpose into the right core. For a backward sweep, absorb Sigma into the left core instead. This maintains the appropriate orthogonality for moving the active pair.
- Two-site optimization allows the shared rank to change. A plain fixed-rank one-site sweep cannot increase its ranks.
- After a complete forward-and-backward sweep, calculate the global relative residual of A u equals f using the full operator representation. Continue until the residual is at most 1e-9.
- A zero right-hand side gives a zero solution directly. The implementation reports failure if the sweep or rank limits prevent convergence.

Sources

- python_implementation/cosmic_rays/tensor_train.py.
- cosmic_ray_report/sections/05_tensor_train.tex.

## Backup: DMRG with an MPO operator

Notes

- Target speaking time: 45 seconds.
- Initialize the unknown cores from the current state, orthogonalize them and activate two neighbors. The frame notation still gives u equals F y.
- An MPO environment carries a bra state bond, an operator bond and a ket state bond. Contract all fixed cores to the left and right into these environments.
- The local matrix entry follows by summing the two active MPO cores against the left and right environments. The result is exactly the projected matrix F transpose A F for that frame.
- Project the known right-hand side through the fixed state frame. Solve the resulting system for the merged pair.
- For at most 512 local unknowns, the code uses a Cholesky factorization of the symmetrized local matrix and two triangular solves. For larger pairs, diagonal-preconditioned conjugate gradients uses contracted matrix-vector products.

Sources

- python_implementation/cosmic_rays/mpo.py.

## Backup: DMRG on binary QTT cores

Notes

- Target speaking time: 45 seconds.
- Use the same two-site variational diffusion solve, now over the entire binary train. Fixed binary cores define the frame and contracted left and right MPO environments.
- Each active pair has two physical indices of size two. Its merged vector therefore contains four times the product of the outer bond dimensions unknowns.
- Solve the projected system using the dense-or-CG local solver, reshape the pair to a matrix with dimensions two times left rank by two times right rank, split it by SVD and move to the next pair.
- A pair can lie within a coordinate or cross a coordinate boundary. Sweep across every bit core and back before checking the global residual.
- Smaller physical dimensions can reduce local work, but more cores and larger bond ranks can increase total work. The runtime comparison must be measured.

Sources

- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.
- python_implementation/cosmic_rays/solvers.py.

## Backup: DMRG implementation controls

Notes

- Target speaking time: 35 seconds.
- The global diffusion residual target is 1e-9. Local SVD truncation and local CG relative tolerance are 1e-13, with maximum state rank 64 and at most twelve complete forward/backward sweeps.
- CG uses zero absolute tolerance, a diagonal preconditioner and at most one thousand iterations. Dense local systems are used through 512 unknowns; MPO dense solves use Cholesky while the Kronecker solver uses a general dense solve.
- Operator quantization uses 1e-13 local relative tolerance. These numerical parameters describe the implementation and are separate from theoretical minimal ranks.
- Failed residual or local-solver checks raise an error. A converged discrete linear solve can still have discretization error relative to the continuous PDE; that is measured with the weighted benchmark norm.

Sources

- python_implementation/cosmic_rays/tensor_train.py.
- python_implementation/cosmic_rays/mpo.py.
- python_implementation/cosmic_rays/qtt.py.
- python_implementation/cosmic_rays/solvers.py.



## Updated introduction and results route

Cooling origin follows the three-model slide. The dimensionless domain introduces its parameter meanings. Spatial Phi and the energy spectrum g are defined before the initial-profile formulas. Separation into an amplitude ODE remains in the analytical-reference section.

Each benchmark now shows the three profile plots consecutively, followed by one summary across profiles.


## Current main-route additions

### Cooling origin

Notes

- Target speaking time: 45 seconds.
- The loss rate b is positive while the energy velocity dE/dt is negative. Before nondimensionalization b has units of energy per time.
- The energy flux in the positive-E direction is minus b times N. At an interval the upper edge supplies inflow and the lower edge carries outflow.
- Taking the local limit of the interval balance gives the plus energy derivative of bN in the PDE. Cooling moves existing particles and does not create a source.
- The quadratic law is prescribed in this verification model. Its coefficient is b0 equals 0.1.

Sources

- \texttt{cosmic\_ray\_report/sections/02\_models.tex}.
- \texttt{cosmic\_ray\_report/sections/04\_finite\_difference.tex}.


### Spatial modes, introducing Phi

Notes

- Target speaking time: 35 seconds.
- Introduce capital Phi as a spatial function before showing the initial-profile formulas. The lower-case g on the next slide supplies the energy dependence.
- The integer mode indices count sine oscillations. Each factor vanishes at the boundary, and differentiating twice gives the negative squared wave number.
- The Laplacian eigenvalue will later turn the diffusion PDE into an amplitude ODE. No tensor approximation has been introduced here.

Sources

- \texttt{cosmic\_ray\_report/sections/03\_analytical.tex}.


### Error benchmark summary

Notes

- Target speaking time: 45 seconds. Summarize the three preceding plot slides together.
- All four methods agree on their shared grids. Changing the tensor format preserves the accuracy of the discrete scheme.
- Localized data have much larger error than modal data because their narrow peak contains many spatial frequencies.
- Refinement changes space and energy together at fixed $\Delta t$. The observed convergence does not isolate temporal order.

Sources

- \texttt{data/results.json}, all three profiles and Models I--III. Summary tables use $n=128$.


### Runtime benchmark summary

Notes

- Target speaking time: 45 seconds. Summarize the three preceding plot slides together.
- TT/MPO is faster than TT/Kronecker in all nine finest-grid cases. Their density representation is the same, but operator contractions differ.
- For single-mode and multimode states, low ordinary TT ranks keep the four-core methods inexpensive. QTT has a longer binary chain.
- For localized Models II and III, QTT is about twice as fast as TT/MPO. This crossover is specific to these measured implementations and states.

Sources

- \texttt{data/results.json}, all three profiles and Models I--III. Summary tables use $n=128$.


### Storage benchmark summary

Notes

- Target speaking time: 45 seconds. Summarize the three preceding plot slides together.
- TT/Kronecker and TT/MPO use the same density storage. Single-mode and multimode ordinary ranks remain small.
- QTT stores the modal states more compactly, while ordinary TT stores the localized states more compactly on this grid.
- The localized QTT runtime advantage accompanies a slightly larger final state. Fewer density bytes do not by themselves imply a faster solve.

Sources

- \texttt{data/results.json}, all three profiles and Models I--III. Summary tables use $n=128$.


### Rank benchmark summary

Notes

- Target speaking time: 45 seconds. Summarize the three preceding plot slides together.
- Exact ordinary ranks are $(1,1,1)$ for the single mode and $(2,3,3)$ for the specified multimode state.
- Localized data start at ordinary rank one. Energy-dependent spreading creates space--energy correlations in Models II and III.
- In Model I, the discrete CN multiplier can create spatial rank even though continuous constant diffusion stays separated.
- QTT maxima measure additional tensor cuts and depend on tolerance. Compare storage as well as rank.

Sources

- \texttt{data/results.json}, all three profiles and Models I--III. Summary tables use $n=128$.


### Peak benchmark summary

Notes

- Target speaking time: 45 seconds. Summarize the three preceding plot slides together.
- Modal process peaks remain near the numerical-library baseline, although final density storage is only a few KiB.
- Localized Model III peaks near 299 MiB for QTT and 716 MiB for TT/MPO. Its QTT density is slightly larger, so the gap concerns other solver costs.
- Full-grid energy-dependent diffusion caches distinct spatial LU factors and stops at $n=16$. Process peaks include operators and temporary arrays.

Sources

- \texttt{data/results.json}, all three profiles and Models I--III. Summary tables use $n=128$.




The refinement table, finest-grid crossover comparison and independent rank audit (former slides 94--96) now begin the backup material after its divider.


## Closing: Thank you

Thank the audience and invite questions. This slide follows References and precedes the backup divider.


## Domain and energy-spectrum simplification

The domain slide shows only T=0.2 and the time step 0.01 under the spatial boundary. The main spectrum slide contains the spectrum definition and normalized plot. Physical motivation, cutoff verification and the closing sentence now form a backup slide, with their original speaker notes.


## Analytical-reference main route

The first amplitude-separation slide is unchanged. It is followed by analytical coverage of all nine prescribed cases and one solution-summary slide for each initial configuration: single mode, multimode and localized. Each gives the formulas for all three models and one sentence explaining their construction. The six detailed slides now form an Analytical reference derivations group in backup.


## Backup order and TT/MPO cooling objects

Backup follows the main talk: momentum-to-energy density conversion, spectral motivation, analytical derivations, symmetric splitting and stability, full-grid LU, TT and QTT DMRG details, and additional benchmark tables and the rank audit. The former main slides 33–34 now appear in the discretization part of backup. TT/MPO cooling uses ordinary m by m upper-bidiagonal A_C and B_C matrices, while diffusion uses MPO representations of A_D and B_D.


## Storage and convergence update

The state-storage slide now includes the QTT entry count, sum over binary cores of 2 rho previous rho next, with d=3 log2 n+log2 m and boundary ranks one. Its former closing sentence and orange modal-rank takeaway are removed. The separate QTT-rank-cut slide is removed. The orange takeaway on the convergence slide is removed.


## Plot-only layout

All 15 benchmark plot slides and the two initial spectrum/profile plot slides retain only their titles and figures. Benchmark legends sit beneath the panels. Commentary remains on the five benchmark-summary slides and in native notes. Initial-profile formulas are preserved in the physics part of backup.
