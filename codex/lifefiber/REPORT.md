# Can the two DESI visits separate the 8378 Å source from its neighbor?

**No. At the brightness observed, simulations assigned the right position only 53–59% of the time.** An ordinary emission-line galaxy at z ≈ 0.6728 remains plausible. The evidence comes from a pattern of previously inspected lines. It cannot identify which object emits them. Nothing here establishes an artificial signal.

I found zero matching HST or JWST observations in the [MAST](https://mast.stsci.edu/) footprint and center searches. The [query log](queries.json) and three VOTables preserve the exact filters and successful statuses. The footprint query includes HLA/HAP, as does a ±0.065° center search. The wider HST/JWST center search extends ±0.2°. Missing footprints, collection names and release limits can hide coverage. [Earlier checks](../spectra/REPORT.md) found no additional resolving spectra. All measurements below use the same DESI exposures of 39627794556128565. This test supplies no independent observing epoch.

## What the wavelengths say

The [plan](PLAN.md) and [correction](AMENDMENT.md) predate extraction of the four additional wavelengths here. The released spectra were already available and previously studied. The two columns below give signed local excess divided by the fitted standard error. Each interval uses a slope, intercept, native resolution matrix and 30.43 km/s dispersion. Blends share one fit, including covariance. A masked core with less than 90% squared profile coverage fails the cut.

| Predicted feature, observed vacuum Å | 124035 | 124142 |
|---|---:|---:|
| Hδ 6863.53 | +0.54 | +0.73 |
| [Ne III] 6638.87 | −0.62 | −1.19 |
| Hε 6643.23 | +0.46 | +1.49 |
| H8 6507.66 | −0.87 | masked |

The fixed signed sum divided by √8 is **0.19**. Of 580 wrong-redshift patterns, 256 equal or exceed it. Removing a fixed stellar template gives 0.23 and 241/580. The deliberately wrong second air-to-vacuum conversion gives 1.20 and 74/580. These tests supply no further support. A post-look [power calculation](power.csv) explains why the null says little. The measured Hβ and brighter [Ne III] fluxes are 0.88 ± 0.39 and 1.01 ± 0.61 in units of 10⁻¹⁷ erg s⁻¹ cm⁻². [Case B illustrative ratios](https://academic.oup.com/mnras/article/518/1/425/6724253) and a [3.32 neon ratio](https://iopscience.iop.org/article/10.1086/308509/pdf#page=30) give a predicted combined matched-filter signal of only 0.88 standard errors. Gaussian simulations with fixed plug-in strengths exceed 3 standard errors in 279 of 16,384 injections, compared with 24 pure-noise draws and 16,384 tenfold injections. Extinction, absorption, line blending, uncertainties in the brighter features and relative throughput could change this estimate.

The six previously inspected secondary lines (excluding 8378) give **4.63**, exceeded or tied by 2/580 shifts. Eleven of twelve measurements are usable, all positive. Removing the strongest line separately at each redshift yields 3.33 and 0/580. Removing both [O II] components yields 2.47 and 10/580. See [measurements](measure.csv) and [shift tests](decoys.csv). Nearby shifts overlap, templates are shared, coverage varies and these lines informed the hypothesis. These ranks have no global significance interpretation. The two visits share the same instrument and line of sight.

## What the fiber can measure

Both [headers](headers.json) show active [atmospheric dispersion correction](https://www.desi.lbl.gov/corrector/). At 8378 Å relative to 5400 Å the model for uncorrected refraction predicts displacements in east and north of (−0.092, −0.340) and (+0.009, −0.331) arcsec. The absolute shift cannot be treated as additional measured pointing leverage. The difference lies mainly east-west, almost perpendicular to the [neighbor](../imaging/sources10.csv). Calculations use the visit midpoint, pressure, temperature, humidity and a Kitt Peak site approximation. Unknown ADC residuals enter as a fraction of [this displacement](geometry.csv), with zero as baseline.

I normalize the fitted line vector by clipped continuum 25–120 Å away. After whitening its joint covariance I fit nonnegative line strengths separately at each position, or at only one. Throughput is integrated over a 0.75″ radius disk with seeing and geometry from [the plan](PLAN.md). The continuum denominator includes both sources weighted by interpolated Legacy broadband colors. A fixed 2.98 doublet ratio includes a stellar continuum color adjustment. One 8298 Å core is masked. The fit uses 13 amplitudes and six free intensities per position. The reported χ² values exclude additive pixel residuals common to all fits.

| Nominal emission shape at northern position | χ² on-star | χ² north | χ² both | Normalized doublet matrix condition | Correct star / north per 4096 |
|---|---:|---:|---:|---:|---:|
| Compact | 11.77 | 12.66 | 11.04 | 55.7 | 2424 / 2383 |
| Circular exponential | 11.77 | 12.12 | 11.38 | 117.5 | 2255 / 2188 |

The [simulations](simulation.csv) use paired noise draws at each exclusive fit. Neither position reaches the Δχ² ≥9 threshold in any nominal draw. At tenfold signal the compact case correctly selects 4057 and 4051, with 3617 and 3636 clearing the threshold. Shuffling noiseless means across visits by line family ruins the bright north assignment (1850/4096 correct). A point at the center predicts almost unchanged normalized brightness, so exchanging its means has little effect. The 8298 single visit cannot be exchanged. The bright extended case reaches only 3497 and 3528 correct even before thresholding.

The nominal joint model puts all 8378 light at the primary. Moving the assumed fiber 0.05″ south on visit one and 0.05″ north on visit two puts all of it at the neighbor. The exclusive Δχ² (north minus primary) spans −0.80 to +7.46 compact and −0.92 to +3.65 extended over the corrected cases. Freeing the doublet ratio leaves the lone 8298 measurement spatially singular. [All variants](sources.csv) include an uncompensated stress case. The nominal preference has no localization value. The models assume steady emission, a shared line profile, circular sources, approximate colors, no guiding variation within each exposure, independent Gaussian pixel errors and fixed continuum normalization. Even those optimistic conditions fail the recovery criterion. An offset or asymmetric emission region would further complicate assignment.

**Best next measurement** is a resolved slit spectrum along the pair, position angle about 8° east of north, with seeing substantially below 1.26″. Compare the cross-dispersion centroid at 8378 Å with that of continuum-subtracted profiles at 8298, 8135 and 6235–6240 Å. A resolved common centroid on the northern object would directly test the contaminating galaxy explanation.

## Replay

Use `sh replay.sh` with Python, NumPy 2.5.5, SciPy 1.18.1 and Astropy 8.0.3 alongside the desi and imaging folders. Optionally pass the raw DESI directory to re-extract both header records after SHA-256 checks. The replay verifies all source inputs and results. Checks cover the vacuum wavelength correction, masked line, prior amplitude, coarse/fine aperture integration, atmospheric sign, visit shuffling (the [O II] pair must share one shuffle and have an independent draw from [O III]), vectorized projections against direct NNLS and injected power. A draft shuffle accidentally tied [O III] to the first [O II] member. Corrected before reporting. The separate online refresh script mast.py uses requests and may change archived query snapshots.
