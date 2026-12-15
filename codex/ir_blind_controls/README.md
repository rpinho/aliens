# Two infrared bands can reveal red variability, but cannot locate its source

A synthetic-only test of 48 simultaneous epochs. No star, observation, alien-life candidate, or outside analysis went into the test. I froze the hypotheses and gates in [FREEZE.md](FREEZE.md) at local commit `2752a32` and the code through `dbcbbc2` before generating the scores. The classifiers receive only two arrays and the declared noise covariance. The generator and labels are visible to the experiment designer. This is outcome-blind simulation, without an independent data custodian.

## Outcome

The covariance projection (A) passed the restricted color screen. Both methods failed the origin gate. **Do not infer dust, an association with the star, or an artificial source from this score.** No real target was scored. The independent sign classifier (B) missed warm injections and exceeded the control ceiling. Comparing classifiers on one suite is model selection, with no separate estimate of generalization to surveys.

| Frozen scenario | A flags / 30,000 | B flags / 30,000 |
|---|---:|---:|
| Bare star, star with constant red flux, spots with constant red flux | 0 each | 0 each |
| Independent random pairs and scrambled epochs | 0 each | 0 each |
| Noise with correlation 0.90 | 1 | 42 |
| 400–700 K varying area | 30,000 | 24,799 |
| 700–1000 K varying area | 30,000 | 14,502 |
| 400–1000 K varying area with correlation 0.70 | 30,000 | 25,952 |
| Unresolved red interloper | 30,000 | 19,576 |
| Common gain variation | 13,944 | 4,245 |
| One simultaneous glitch | 0 | 0 |
| Four simultaneous glitches | 30,000 | 0 |
| Attenuation changing more at 4.6 μm | 6,086 | 141 |

A flagged 1 of 240,000 primary controls and recovered 90,000 of 90,000 primary injections. For A the largest primary control upper limit was 0.0189% and smallest primary injection lower limit was 99.9872%. B reached 0.1892% and 47.7748% respectively. These are pointwise Wilson 95% limits conditional on the generator. Each scenario has 30,000 independent draws. Neither limit describes a real survey, a simultaneous bound across scenarios, nor the probability a selected source contains dust.

### Sensitivity and failure modes

- At 1% noise in each band, A recovered 0.25%, 37.43%, 98.01%, and 99.997% at band-one RMS amplitudes 0.5%, 1%, 2%, and 3% of stellar band-one flux. Primary injections use 5% RMS. A 400 K component normalized this way has unusually large red flux. The experiment does not fix bolometric luminosity or predict detection rates in a population.
- For 5% area-driven flux RMS at 1200, 1500, and 1800 K, A recovered 99.55%, 11.19%, and 0.013%. At 1000 K with emissivity proportional to frequency squared, recovery fell to zero. Varying temperature at fixed area near 1000 K gave 7.17%. These mechanisms change the slope, the amplitude, or both.
- Independent stellar variability at 10% RMS reduced recovery to 65.30%. A recovered all single-cycle signals, then zero with a quarter-cycle lag between bands. A spatially unrelated pair in the same phase passed every time. The slow cycle gave B just 3 hits in 30,000 because adjacent differences were small.
- Under strong correlated noise with σ=(0.04,0.08) and ρ=0.95, A flagged 1 of 30,000 with correct errors and 29,907 with errors declared independent at 0.01. At ρ=0.70 and the same misreporting, A flagged 22,272. Each frozen row has independent draws. A matched post-hoc rerun on identical noisy curves gave 2 versus 29,895.

[All 34 scenarios with intervals](results/pooled.csv) · [Per-seed counts](results/by_seed.csv) · [Gate decisions](results/decision.txt) · [Additional attacks](results/referee.csv)

## Why the contrast can work

Let x and y be centered flux densities in the same linear units per Hz. A stellar continuum at 4000–5000 K has monochromatic y/x of 0.6183–0.6404. A changing area of 400–1000 K blackbody emission gives 1.2551–6.3811. For λ₁ < λ₂, the log derivative of Bν with respect to log T is z/(1−exp(−z)), z=hc/(λ kT). This function increases in z because exp(z)>1+z, so B₂/B₁ falls with T. For cool spots on a hotter star, subtracting the redder, fainter spot spectrum yields a positive contrast ratio below the hot star's own ratio by cross multiplication. A constant red flux cancels when centered. These inequalities apply to this continuum model and matched absolute flux scales.

For the threshold c=0.80, define u=(1,c) Σ⁻¹ (x,y)ᵀ and v=y−cx. Their Gaussian measurement noise has zero covariance because (1,c)·(−c,1)=0. On the exact boundary r=c, v has no intrinsic signal. With independent epochs, constant covariance, and centered u, conditioning on u makes the normalized dot product in A standard normal. Subtracting the mean projects onto the centered subspace, where u already lies. The one-sided probability above 4 is 0.00003167 before the correlation and leverage filters. A boundary simulation gave 1 of 30,000. This argument covers the boundary only.

For B, under Gaussian noise the sign-agreement probability for one pair is ½+arcsin(corr(Δx,Δv))/π. Positive correlation can inflate it above ½. For ρ=0.90 with equal errors the binomial tail is 0.1527% (observed 0.14%). For ρ=0.95 and b/a=2 it is 42.74% (observed 42.78%). The calculation assumes independent pairs.

## Referee checks beyond the frozen grid

These stress tests use a new seed and leave the original selection and scores intact. They expose limits on any future use.

- **Covariance can reverse the statistic.** If a,b are band errors, the signal coefficient of u for slope r, multiplied by det Σ, is b²−cρab+(ca²−ρab)r. For a=0.01, b=0.007, ρ=0.999 it is negative throughout the stellar interval. Thus u and v both point opposite to the stellar fluctuation. A flagged 30,000 of 30,000 bare stars despite correct errors. A sufficient domain check is b>cρa, since the coefficient is then positive at r=0 and at r=c and linear between them. The diagnostic column with this check abstains on the entire example. This is no recovery of lost information. All frozen rows satisfy the check.
- **Time correlations matter.** Repeating six independent ρ=0.90 noise draws eight times each made 2,363 of 30,000 noise curves pass. Marginal per-epoch covariance alone is insufficient.
- **Relative units change the null.** Scaling each band to its own stellar mean turned the bare-star slope into one. Even transforming the error bars correctly while retaining the absolute-flux cut flagged 12,579 of 30,000. Magnitudes, percentages and uncalibrated band counts cannot be substituted directly.
- **The source is unidentifiable.** The same observed series (x₀+s, y₀+rs) can be produced by changing emission at the star or by an unrelated red source with the same light curve plus a steady star. Their probability laws coincide under the same noise. No binary classifier on these data can have sensitivity exceeding its false positive rate on that exact twin. Instrument gain acting on the total color can also mimic variability. Four aligned glitches evade a single-epoch leverage bound.

Actual use would require measured passbands and atmospheres, verified absolute calibrations and covariances, independently timed epochs, instrumental and field-star controls, and spatial evidence or other data that discriminate the source. Finite passbands, molecular features, changing spot temperature, time-dependent errors, censoring, irregular sampling, and selection over many targets are outside these simulations. No frequency of occurrence or prior probability for any contaminant was assumed.

## Reproduction

Run `./run.sh` from a copy with a C++17 compiler, POSIX shell and Python 3.8+ standard library. Six processes use three seeds for both models, with the same 1,020,000 distinct curves scored by each. No network, package install, or target data are needed. The script runs regression checks, regenerates the CSVs and gate decisions, and runs the separate referee tests. Floating-point library changes may affect threshold cases. The local comparison used Apple clang 21.0.0, arm64, and Python 3.15.2.

To check from a local Git checkout, run `git clone --no-local . ../ir-check`, then `cd ../ir-check && ./run.sh && git diff --exit-code -- results`. If distributing without Git metadata, preserve the reference results directory before rerunning and compare it with `diff -ru`. The source files use only built-in libraries.
