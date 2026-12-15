# Three paired SPHEREx colors test a stable continuum

**A smooth stellar continuum behind a fixed extinction screen cannot reproduce all three simultaneous color pairs within the chosen tolerance. A more realistic stellar-atmosphere test failed its sensitivity check and stayed closed. Changing the extinction between pair observations remains a viable counterexample.** This does not identify the source of excess light.

## What “same epoch” means

For Hestia-2 (Gaia DR3 5628404318169472), [SPHEREx observes two channels at a time](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/results.html). We extracted new D1/D2 cutouts and matched them with previously measured D4/D5. D3/D6 was already available. Of 59 new exposures, 39 entered a matched color. Every accepted matched pair has equal reported midpoints. None combines all six wavelengths at one instant.

| Pair | Usable observations | Median short / long wavelengths in μm | Counts by season |
|---|---:|---|---|
| D4 / D1 | 20 | 0.873 / 2.895 | 6, 5, 9 |
| D5 / D2 | 19 | 1.249 / 4.003 | 6, 8, 5 |
| D6 / D3 | 14 | 1.855 / 4.599 | 4, 4, 6 |

The shortest span including at least one observation of each pair type was 4.689, 1.223 and 9.156 days in the three seasons. Color-independent fluctuations cancel within a pair. Color changes between pairs remain possible. Prior D3–D6 results were known, so this is a test of added wavelengths using partially shared data.

## Result for the passing model

Each spectrum was evaluated at each observed wavelength. For each pair type the statistic is the median log observed-to-predicted flux ratio, then the largest absolute median across the three pairs. Exponentiating gives a mismatch factor of at least one. A single value ≤1.25 was required. This is a tolerance rule on three medians, not a likelihood or a confidence interval. No historical optical color, luminosity, distance or foreground constraint enters the fit.

The aperture calculation compared 87 smooth continua with 210 [Gordon et al. extinction settings](https://doi.org/10.3847/1538-4357/accb59) each. R_V spans 2.3–5.6 and E(B−V) extends to 3.0. Of 18,270 combinations, none passed the joint tolerance. The best discrepancy was **1.498** overall, and 1.459, 1.438 and 1.537 within the three seasons. For the best pooled model the median observed-to-predicted ratios were 0.674, 1.244 and 1.498. Each pair could fit separately.

A secondary calculation used exact Planck functions in place of interpolation and recovered 1.498. Letting the reddening vary independently for the three pair types while retaining a single continuum and R_V gives a discrepancy of **1.235** for one combination even with E(B−V) ≤0.35. With E(B−V) ≤0.70 the best discrepancy is 1.018 and 26 continuum/R_V combinations pass. This deliberately flexible construction assigns different reddening to different detector groups. It neither reconstructs an extinction history nor checks these smooth shapes against Gaia or 2MASS. It shows why the data cannot exclude all changing screens. See varying.csv and timing.csv.

## Why the primary stellar grid stayed closed

The atmosphere grid used 354 Castelli–Kurucz spectra and free-position effective PSF measurements. Both candidate methods had zero flags in 99 real comparison stars and 100% recovery in 10,000 resampled strong injections into those stars. The 90th-percentile discrepancies were 1.009 for the atmosphere method and 1.156 for the aperture method. Direct and residual-scramble null checks returned no flags. Sign flips and pair averages bound the discrepancy at the generating template. They are not new stars or independent spectra. The 99 stars qualify on their paired observations. This subset can differ from the previous all-exposure sample because its signal-to-noise cut is on paired frames only.

In a separate test at representative wavelengths, each method rejected zero of 3,000 simulated nulls. The atmosphere method recovered **85.0%** of the 3,000 strong injections, missing the required 90%. Recovery was 69.7% for the coolest simulated group. The smooth method recovered 100%. These injections multiplied the input spectrum by the wavelength-dependent ratio for a nominal 4500 K star plus a smooth 800 K component of twice the star's 4.70 μm signal. This is a reference signal, not an inferred temperature. A post hoc prescription adding a component to each star's own spectrum yielded 91.2% atmosphere recovery. It does not change the frozen decision.

The atmosphere comparison therefore has **no target score**. The PSF was still used for standard quality selection. In the simulations, varying extinction across pair types caused 22.4% and 33.3% false flags for the two methods. A Planck spectrum omits stellar absorption and emission structure. A shared foreground extinction family, no detector-specific gain changes, unresolved point sources and nominally equal pixel areas are assumptions. The PSF and aperture paths share masks and input pixels. Thresholds, isolated-source models and exposure sampling all affect sensitivity. No joint rejection of ordinary reddened stellar spectra follows.

## Replay privately

Use `PY=/absolute/path/to/python ./replay.sh` with Python 3.13.17 and requirements.txt. It reruns both calibration paths and only the passing target method, followed by a separate analytic check and regression tests. SOURCES.md lists data provenance. PLAN.md was frozen at 3a228a0. The failed simulation and field gate logic were saved in 08e8391, field results in dd0cfd5 and the authorized target evaluation in 1469b72. Details appear in synthetic.csv, diagnosis.csv, gates.csv, object_pairs.csv and target.csv.
