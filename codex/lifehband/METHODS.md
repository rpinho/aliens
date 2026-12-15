# Derivations and audit log

2026-12-13, private. Initial freeze in PLAN.md. ADVERSARIAL, FEEDBACK, SEASONS, WITHIN, TIME, ROT, RATIO and COLORS record subsequent challenges and what was known before each. Results are deterministic diagnostics on selected, already inspected data. Indices 0 and 1 are optical g and r, then 2–157 are measurements sorted by spectra() and 158–166 are the later D3 additions in file order.

## Static mixtures

For ordered sampled supports, all wavelengths in band j are shorter than all in m. With x=hc/(λkT), the derivative of log Bν with respect to log T is x/(1−exp(−x)), strictly increasing in x since exp(x)>1+x. Thus a short/long monochromatic ratio increases with T. Cross-multiply the inequality at two temperatures and sum with positive products of response weights to obtain the same for the integrated bands. Any common extinction is incorporated into those weights. The mixture ratio is bounded by the largest individual ratio. This holds even for continuous nonnegative measures with finite flux, by integration.

Let S be the unit stellar flux, D the unit thermal template at the cap, l,h measurement limits, and E in [a,b]. The attenuation is nonincreasing in E. An upper bound Q on every cool j/m ratio is D_j(a)/D_m(b). Stellar scale s is at most A=min_i h_i/S_i(b) for any selected anchor subset. For a static spectrum,

    l_j ≤ s S_j(E) + Q [h_m − s S_m(E)] ≤ Q h_m + A max(0, S_j(a) − Q S_m(b)).

Divide the last expression by l_j. For each E cell, minimize over tested pairs, then maximize over cells. A result below one excludes every E. Pairs were selected from inspected observations, which is valid for a deterministic infeasibility demonstration. A subset can fail to find a contradiction. Cell width 0.0001, tests also at 0.00005. Numerical evaluations use double precision, no formal directed rounding. The bracket refers to the tabulated response model and tolerances, not thermometer precision.

Untrimmed responses overlap in five of seven pairs. Applying whole-band monotonicity there is unsafe. A constructed pair in verify.py has ratio 40.42 at 300 K and 0.0139 at 800 K. For each individual numerator wavelength, restrict the denominator sum to wavelengths strictly redder, then bound each term separately and sum. Because discarding denominator flux only increases each ratio, this is valid though weaker than optimal. Full-response upper/required values at 555 K are 0.9500 joint and 0.9946 IR (Cent). At 627 K both full profiles give about 0.99865 joint. Outside the G23 tabulation, attenuation clamps to the last sample beyond 5.1 μm in the most extreme untrimmed tails. Negative laboratory responses are clipped in both variants.

For a static spectrum, the pseudo-mags are g−c_g(g−r) and r−c_r(g−r). The inverse linear transform has nonnegative rows summing to one for these measured coefficients. Each PS1 magnitude within 0.10 of the inverse center is therefore necessary. The search and direct certificate check both actual pseudo-magnitudes. For changing spectra at different visits this inversion is generally unsafe. within.py omits the two optical bands. ratio.py uses the independent bounds below.

## Variable-area mixture

Assume the same thermal spectrum per unit apparent area each time. For a candidate finite peak/trough ratio R, or a log-amplitude rate L and time gap Δ with R=exp(LΔ), we require

    l_j ≤ s S_j(a) + R Q [h_m − s S_m(b)].

Replace the cap in Q by the upper equilibrium temperature for this E cell using A, rounded upward to 0.001 K. The right denominator h_m−sS_m(b) is positive over [0,A] for every retained pair (tested). A necessary R is at least the smaller of the two endpoint values of

    (l_j−s S_j(a)) / (Q [h_m−s S_m(b)]).

The linear fractional function is monotone or constant on this interval. Take the maximum over IR pairs and the minimum over allowed E cells, with a floor of one. For rates use log of this floor divided by time separation at each pair, with circular separation for exact repetition. Coincident times use a tiny positive denominator to weaken the bound conservatively. The maximum-normalization bound A uses IR only. The independent variable construction checks existence directly at a fixed mass and self-consistent stellar amplitude. The first mass row uses 0.6000023 to test a lower bound valid for all M≥0.60.

ZTF visits are separated by 0.04 d but each is within 0.51 d of D6 #76. When testing R≤3 or log rates ≤1/day chronologically or ≤4/day folded, the amplitude at each optical time is less than 10 times the amplitude at #76. Ordered ratios at 555 K bound added light in *both* bands at *both* times below 10⁻⁸ mJy. Both components have g flux no larger than r. The thermal test uses only the r support redward of all g as a lower denominator. Since c_g<0, pseudo-g is fainter in magnitude than g, so observed pseudo-g implies g>5 mJy, stellar g and r >4.99 mJy. The corresponding shift in each pseudo-mag is below 10⁻⁷ mag even after applying color coefficients. ratio.py intersects stellar amplitude intervals from each point with this explicit allowance, using endpoint bounds for both signs of the color terms. Larger R or L already exceeds every reported bound. A preliminary shortcut using the static transform across optical times was withdrawn, with positive slope and flux tests replacing it.

## Independent checks

* prep.py tests 8192 generated positive mixtures, 8192 forced contradictions and cap saturation. It rejected 3838 of 8192 arbitrary flux shuffles. verify.py tests 8192 overlap examples with random responses, mixtures and attenuation and 8192 forced violations. It rejected 2608 shuffles. These loose one-sided inequalities are poor classifiers of random data. No false-alarm interpretation.
* controls.py tests 8192 variable mixtures with true ratio supplied and independent stellar bounds, 8192 forced contradictions and 8192 sharp single-temperature examples. A shuffle of all 8192 matching ratios fails all equality tests. independent.py recomputes candidate spectra using SI constants, verifies color and residuals, and compares a gridded mixture LP. The LP shares fixed response weights with the other methods.
* slope.py uses the saved rounded parameters and SI constants to recheck the variable fits. It obtains a positive amplitude interval at each of 101 visits by intersection over simultaneous measurements. Extreme irrelevant tails are clipped to just outside [smallest upper, largest lower], which never increases minimum log slope. For log intervals [a_i,b_i] in a metric d, the smallest feasible Lipschitz constant is max positive(a_i−b_j)/d(i,j). Necessity follows immediately. The extension max_i(a_i−L d(i,t)) attains it and is checked at all points. A greedy maximal feasible prefix algorithm gives the fewest contiguous constant blocks, since any feasible first block ends no later. An independent dynamic program agrees. The 0.7852 example has five blocks only at its fixed parameters. No physical significance is assigned to their transition dates.
* Thermal luminosity ratios use isotropic flux normalized to a black surface with the same apparent area. energy.py checks an independent numerical integral against Stefan–Boltzmann. The area can represent a changing normalization, not necessarily mass being created or destroyed.
* Clean checkout a476aee completed replay with no differences. Later documentation and bolometric integration are replayed again in a separate clone. Original source is retained locally without uploading the measurements.
