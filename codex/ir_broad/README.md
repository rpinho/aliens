# A broad infrared rise in Hestia-2 compared with 12 Gaia analogs

**SPHEREx sees the source about 2.3 times redder in D5/D3 than similar field stars and about three times redder in D6/D3.** The D5 measurement is outside the earlier D6-only result. These are relative flux ratios. They do not establish where the additional light originates.

We used 106 quality-selected SPHEREx observations of Gaia DR3 5628404318169472 across three observing seasons from 2025 to 2026. The trial was frozen after the D6-only analysis and before measuring the target's D3–D5 stamps. Both the free-center effective point-spread function (PSF) fit and direct aperture sum crossed the predefined D5/D3 >1.18 and D6/D3 >1.35 thresholds.

| Detector | Median μm | Points | PSF, relative to D3 and peers | Aperture, relative to D3 and peers |
|---|---:|---:|---:|---:|
| D3 | 1.887 | 20 | 1 | 1 |
| D4 | 2.878 | 24 | 1.420 | 1.411 |
| D5 | 4.051 | 23 | 2.317 | 2.338 |
| D6 | 4.703 | 39 | 3.022 | 2.964 |

Each exposure is normalized by a 4500 K blackbody evaluated at its wavelength. We calculate the median for each detector, divide by D3, then divide by the median analog ratio. These are detector summaries over sampled wavelengths, not monochromatic calibrated fluxes. The 12 peers differ from the target by ≤0.166 mag in Gaia BP−RP, ≤1.655 mag in G and ≤1.351 mag in estimated absolute G. Absolute G uses positive parallax without dereddening. D6 reuses prior data under a stricter common mask.

## Robustness

- Across the three seasons the primary D5/D3 values were 2.265, 2.324 and 2.388. D6/D3 was 2.854, 3.040 and 3.180. Using a 4000 or 5000 K normalization or color-only matching kept the primary D5/D3 within 2.273–2.361 and D6/D3 within 3.013–3.059. These are sensitivity checks, not error bars.
- A secondary check after the primary result restricted D3 and D6 to the same observing midpoint. Fourteen pairs yielded 3.086 with the PSF fit and 2.972 with aperture sums. A brightness factor common to the simultaneous measurements cancels. This removes one timing artifact, while chromatic variability and blends remain possible. There were no simultaneous D4/D5 pairs in this sample.
- Of 723 potentially suitable reference stars, 123 passed four-detector coverage and 96 qualified for leave-one-out analogy checks. Neither method flagged any of the 96. Even assuming independence, zero of 96 gives an upper one-sided 95% binomial bound of 3.07%. No control D5/D3 exceeded 1.106. D6/D3 90th-percentile absolute departures from unity were 5.01% and 5.56%. The later paired test had 0/95 flags in either method.
- Each method returned zero positives in 10,000 direct, scrambled and random-pair draws per case. Both recovered every field injection of an 800 K blackbody supplying half of the light at 4.70 μm, but only 10.28% jointly when it supplied one quarter. Independent simulations of 3,000 clean image sequences yielded zero null flags and recovered all 3,000 strong injections. All 3,000 red components displaced by 1.65″ also passed. Integrated color alone cannot locate the source.
- A 30% D3-only depression caused 90.56% joint false flags. A toy differential screen with A_V=3 mag and exponent 1.3 at fixed peers caused 95.05%, versus zero for exponent 2.0. Neither example is a measured extinction. No specific temperature, dust identification, physical association or technological interpretation follows. See LIMITS.md.

## Offline verification

Run `PY=/absolute/path/to/python ./replay.sh` with Python 3.13.17 and requirements.txt. The bundled detector stamps and headers allow offline replay. An independent scalar calculation verifies every primary ratio. See holdout_photometry.csv (season 0 for pooled measurements), holdout_pairs.csv, control_photometry.csv, gate.csv, stress.csv, render.csv and pair_gate.csv. SOURCES.md gives provenance.

The local freeze sequence was cfabafb, 1b59675, 7dd3d9c and control seal 7ef25d9 before extracting the target in 514ad40. PAIRED_PLAN.md was added afterward in c58dd00 with paired control seal 5b1f260. These files are for private review.
