# Before simulation

This is a prospective, synthetic-only comparison. No observational data, target-specific constants, or comparison results are inputs. All temperatures, noise levels, bands and cadences are illustrative. The band centers are 3.4 and 4.6 μm. Use linear flux density per Hz in both bands, scaled to stellar band-one flux of one, with no color correction. Treat 14387.77 μm K as the Planck exponent constant. Define B_j(T) proportional to λ_j^-3 / expm1(14387.77/(λ_j T)) and r(T)=B_2/B_1.

## Hypotheses

For 48 simultaneous epochs fit the direction of variability after removing both constants. Model the variable component as one scalar light curve multiplied by (1,r). Alternatives are a fixed-temperature blackbody changing area, with r above 0.80. Controls include a 4000–5000 K star varying in brightness, with any constant additive red source, and changing coverage of spots 300–1500 K cooler with slope [B₂(T)−B₂(Tspot)]/[B₁(T)−B₁(Tspot)]. Uniform temperature draws. No temperatures inferred from mean colors. A positive test is a red direction of variability. Its origin has an additional gate.

## Contest

- **A** projects centered fluxes onto coordinates u=(1,0.80) Σ^-1 (x,y)^T and v=y−0.80x. Σ is the supplied per-epoch measurement covariance, common across epochs. Require sum(u v) / sqrt(sum(u²) Var_noise(v)) ≥4, Pearson(x,y) ≥0.65, and no epoch accounting for over 30% of either band's centered sum of squares. Zero variance or invalid data fail closed.
- **B** uses 24 disjoint consecutive pairs. Require at least 21 strict agreements in sign between Δx and Δy−0.80Δx. Zero differences are misses. No covariance used.
- Reject malformed inputs, invalid Σ, or nonfinite outputs. No outlier removal, fitting of thresholds, or post-hoc voting. Run each model separately in parallel with the same draws. Three independent seeds 1103, 2707, 6199 with 10000 trials per seed per scenario. Pool within scenario. Use two-sided pointwise 95% Wilson bounds, z=1.95996398454.
- A classifier qualifies for the idealized screen only if every primary control upper bound is ≤0.001 and every primary injection lower bound ≥0.90. Among qualifiers maximize the smallest injection lower bound. Tie to B. Require **all** contaminant upper bounds ≤0.01 to claim origin. Failure closes that use. Neither gate authorizes scoring a real target in this exercise.

## Generator

Common specification unless noted: independent unit-variance uniform fluctuations in [−√3,√3], 0.05 RMS x variation, independent Gaussian measurement noise σ=0.01 in each band, true Σ supplied. Stellar baseline (1,r_star) plus constant (0.25,0.25 r_dust), T_dust uniform 400–1000 K. Dust variation changes this red component; star variation changes the stellar component. For spots use unspotted stellar baseline plus constant red light and subtract the spot contrast for coverage uniform 0–50%. Constant offsets are nuisance quantities.

- Primary controls: noise only, bare variable star, variable star with constant red flux, variable spots with constant red flux, scrambled dusty epochs (random permutation of noiseless y), random pair of independent dust curves, correlated measurement noise only (ρ=0.90), and variable star with constant red flux under known ρ=0.90 noise.
- Primary injections: 400–700 K and 700–1000 K, plus 400–1000 K at ρ=0.70.
- Stress injections: 400–1000 K at x RMS 0.005, 0.01, 0.02, 0.03; 1200, 1500, 1800 K at 0.05; 1000 K and emissivity proportional to ν²; 1000 K changing temperature over 950–1050 K with fixed area normalized to mean-state x dust flux 0.25; independent stellar RMS 0.05 or 0.10 added to dust variability; one slow sinusoidal cycle with random phase; y delayed by a quarter cycle on that wave.
- Contaminants: exact variable red interloper with the injected law; common fractional gain fluctuations RMS 0.05 on a constant star plus red flux; one and four positive coincident 0.3,0.6 glitches on noise; noise only with ρ=0.95 and σ=(0.04,0.08) both correctly reported and misreported as independent 0.01; the same excess error with ρ=0.70 misreported; a red systematic with slope 2 and RMS 0.025 shared across both bands; shared sinusoidal phase between unrelated sources; a star attenuated by a uniform optical depth 0–0.3 at band one and 1.5 times that at band two.
- Report the whole grid. Attacks are diagnostics, never additional training. Check formulas numerically and analytically, write regression tests, and rerun from a fresh local clone with byte comparison.
