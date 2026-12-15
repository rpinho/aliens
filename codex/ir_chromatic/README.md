# Does Hestia-2's red light come from an offset source?

**The measured shifts are much smaller than expected if a source fixed at the star's 2010 position produced all the broad infrared excess and contributed no D3 light.** This is a test of a specific blend geometry. A close neighbor, a contaminant also bright in D3 or multiple sources can evade it. These data do not establish physical association.

The earlier SPHEREx color measurements and D6 position were known before this trial. In those images, D5/D3 and D6/D3 exceeded similar stars by factors of 2.32 and 3.02. The present test reuses those images with a newly frozen differential position analysis. The shorter-wavelength sky offsets were held back until the checks passed. Gaia DR3 5628404318169472's fixed 2016 coordinate selects a stamp, then both models fit their own centroid. Neither is a forced position. We subtract a per-frame field offset and the corresponding median difference for twelve Gaia analogs.

## Shifts in arcseconds

“Along” is projected onto Gaia's proper-motion direction. “Predicted” assumes that a stationary red source coincided with the star at 2010.21. Negative values trail the star. The test thresholds were along <−0.40″ or radius >0.50″.

| Pair | Model | East | North | Along | Radius | Predicted along | 90th percentile control radius |
|---|---|---:|---:|---:|---:|---:|---:|
| D6 minus D3 | Instrument effective PSF | +0.107 | +0.021 | +0.019 | 0.109 | −1.103 | 0.237 |
| D6 minus D3 | Circular Gaussian | +0.015 | +0.237 | −0.215 | 0.237 | −1.103 | 0.326 |
| D5 minus D3 | Instrument effective PSF | +0.070 | +0.078 | −0.047 | 0.105 | −0.944 | 0.188 |

The D6 comparison uses 14 simultaneous pairs. D5 uses season medians over three seasons, with 23 D5 and 20 D3 images. A separate Gaussian D5 measurement stayed closed because its 0.363″ control 90th percentile exceeded the 0.35″ requirement. The preselected primary uses the local effective point-spread function (PSF).

The two D6 models differ by 0.234″ along the track. The primary seasonal projections range from −0.164″ to +0.129″. The field-only D6 offset was (+0.043″,+0.033″) before the matched-star correction. These sensitivities preclude treating a small offset as a precise displacement. Among comparison stars 54/95 D6 and 40/96 D5 primary radii were at least as large as the target's. Neither primary test flagged any control. The Gaussian D6 radial test flagged 2/95 controls.

## When a blend escapes detection

To first order, the red-minus-blue centroid shift is the source separation vector multiplied by the difference in contaminating fractions. If D3 follows the ordinary star, the simple model assigns about 2/3 of D6 and 0.57 of D5 to the extra source. With a D3 contamination fraction f, these differences shrink by a factor of 1−f under the same stellar-color assumption. They are scenarios, not measured contaminant fractions.

| Separation | Fraction of D3 from contaminant | D6 radial recovery | D5 radial recovery |
|---:|---:|---:|---:|
| 0.50″ | 0 | 9.28% | 1.81% |
| 0.75″ | 0 | 54.83% | 21.31% |
| 1.00″ | 0 | 94.47% | 82.46% |
| 1.65″ | 0 | 100% | 100% |
| 1.65″ | 0.50 | 71.88% | 38.00% |
| 1.65″ | 0.80 | 1.18% | 0.24% |

These are 10,000 random-direction draws per row with added empirical primary control errors. They reuse the finite control samples. They do not set confidence bounds. Direct, sign-scrambled and distinct-pair null draws produced no primary flags. In a separate detector simulation, all 3,000 nominal fixed blends passed both primary rules and all 3,000 nominal random-direction blends passed the radial rule, with no primary null flags. A source-specific −0.60″ calibration shift along the track caused false projected flags in every primary null image sequence. See images.csv, gates.csv and sensitivity.csv for failures and alternatives.

## Limits and replay

- The detector simulation uses clean, sky-subtracted stamps, cubic PSF rendering versus bilinear fitting, Gaussian noise and actual detector orientations sampled within season. It omits spatially varying backgrounds, detector artifacts, mask selection and exact cross-detector phase correlations. The empirical star test includes real images but lacks guaranteed clean labels. The two tests bracket different assumptions.
- Both estimators share pixels, masks and reference stars. Reference stars overlap each other's field solutions. Parallax is omitted, amounting to a few mas for the target. Color-dependent detector distortions and variable red fractions could move the centroid differently in different visits. A flux-weighted centroid is only approximate for a one-source PSF fit.
- A stationary object aligned today instead of in 2010, a moving contaminant, a very close companion or cancelling components remain possible. A D3–D6 result does not locate 12 or 22 μm emission from a different epoch. It does not identify dust or any other mechanism.
- The original plan is in PLAN.md, local freeze aaa6e9c, simulation and estimator commits 502c01c and 60177f7, control seal a8f23e1, unblinding b354443. For offline replay run `PY=/absolute/path/to/python ./replay.sh` with Python 3.13.17 and requirements.txt. Compressed detector stamps are included. See SOURCES.md for retrieval and attribution, holdout_stats.csv and holdout_seasons.csv for results. Private analysis.
