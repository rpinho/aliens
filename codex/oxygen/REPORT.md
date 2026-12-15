# Does oxygen predict the weaker line?

Two of the [DESI repeat features](https://github.com/rpinho/desi-laser-line-search-2026) have a possible explanation in ordinary light from distant galaxies. This separate calculation checks only whether the weaker of two emission lines from doubly ionized oxygen behaves as expected. The 8012 Å object is the better match. The 8378 Å object needs a better measurement. Neither object has a secure classification from this test.

| DESI target | Fitted bright line | Implied redshift | Predicted weak line | Predicted flux | Measured flux | Improvement in χ² over zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 39627803049591059 | 8011.635 Å | 0.59969 | 7934.940 Å | 1.022 | 0.974 ± 0.375 | 6.73 |
| 39627794556128565 | 8378.040 Å | 0.67285 | 8297.836 Å | 1.402 | 0.853 ± 0.659 | 0.98 |

Flux units are 10⁻¹⁷ erg s⁻¹ cm⁻². Errors are conditional on the predicted center and width and assume the supplied pixel weights. Fitting both visits together and then inspecting them separately reuses the same data. No correction for selecting the targets or the possible species has been made.

For the first object, most of the support comes from visit 101891. The measured weak-line significance is 2.85 in that visit and 0.93 in visit 101890. The combined value ranges from 2.55 to 2.65 across the four baseline choices. For the second, **all four pixels within 1.6 Å of the predicted center are unusable in visit 124035**. The fit in that visit relies on the wings and cannot count as an independent measurement of the core. Visit 124142 gives 1.10. Across baseline choices the combined result ranges from 1.07 to 1.40.

## Method

Only the brighter line sets the center, intensity and Gaussian width. I used the DESI resolution matrix, local continuum and native pixels. I predicted the companion using [vacuum wavelengths 5008.239 and 4960.295 Å](https://www.mdpi.com/2073-8994/14/2/266) and [Storey and Zeippen’s intensity ratio of 2.98](https://academic.oup.com/mnras/article-pdf/312/4/813/18634438/312-4-813.pdf). The companion fit uses its own continuum, without moving the center. Primary and companion windows do not overlap. The fitted widths are nuisance parameters. The subpixel approximation distributes line flux linearly between neighboring input bins, integrated over a Gaussian.

For context, I moved the predicted companion by 8 through 160 Å in steps of 4 Å on either side, skipping positions within 25 Å of the primary. None of 65 displaced locations matched the predicted improvement for the first target. Two did for the second. The windows overlap and noise varies with wavelength. These counts do not give a false alarm probability. The hypothesis was chosen after a different analysis examined the same spectra. The best next check is new spectroscopy on a different fiber or instrument covering multiple predicted lines.

## Replay

Run `python3 predict.py` and `python3 validate.py` here with NumPy and SciPy. The [initial test description](TEST.md), [line fits](fits.csv), [displaced controls](offsets.csv) and native [DESI DR1](https://data.desi.lbl.gov/public/dr1/) target data are included. The validator checks the stored instrument response with a second implementation and injects synthetic lines into all twelve windows. The combined arrays use keys 18027 and 31402. Individual visits use the six-digit exposure IDs. The optional extraction script documents the selection from the wider investigation’s local data cache. No cache is required for replay.

Credit to the DESI Collaboration and the DESI DR1 data release. This exploratory follow-up is separate from the published 89-item audit.
