# VISTA also sees extra light north of the DESI 8378 Å source

The northern light is visible in a third imaging survey. **In VISTA Z and Y, the strongest excess lies along the predicted direction, 1.26 arcseconds from the main source.** None of 27 Z or 28 Y comparison stars matched it even when tested in 36 directions. The observation strengthens the case for blended light. It cannot tell us which object emitted the DESI line.

![VISTA images of the primary and the predicted companion, with a second row showing stellar profile subtraction](field.png)

The cross marks the estimated center of the primary. The circle marks the northern object predicted by the earlier [Legacy Surveys analysis](../imaging/REPORT.md). A separate source about 3″ south lies near the lower edge. The images have a pixel scale of about 0.34″ and seeing around 0.9–1.0″. The [earlier KiDS images](../spectra/REPORT.md) also show a northern excess.

## The primary color test remains inconclusive

The [plan](PLAN.md) specified J and Ks as the primary bands. Both missed the required peak signal-to-noise ratio of 15. The target reached 10.0 in J and 5.1 in Ks. We cannot claim a measured color difference or a redshift from this test.

| Band | Peak signal to noise | Directional excess | Largest control in any direction |
|---|---:|---:|---:|
| Z | 30.3 | 12.31% | 8.55% |
| Y | 17.9 | 18.46% | 15.40% |

These secondary measurements use a Gaussian aperture of width 0.38″ at the predicted position, subtract the same aperture on the opposite side and divide by the central aperture sum. They are contrasts, not fractions of total flux. Both exceed every comparison at widths 0.30″ and 0.50″ too. The predicted position was fixed before acquiring any VISTA data. These are tests of an object already selected for asymmetry in other images.

## Checks after seeing the primary failure

We [transferred the Z position](FORCED.md) into the fainter images using comparison stars. Subtracting an empirical stellar profile leaves a peak 0.22–0.30″ from the predicted companion in each of five filters. In Z, the companion-to-primary flux ratio is 0.16 if both objects are unresolved or 0.25 with a 0.50″ exponential companion. In Ks the corresponding fixed-position estimates are 0.55 and 0.87. Nearby sky patches give much greater scatter in Ks. A common positional shift also changes its inferred ratio. These model-dependent estimates cannot reopen the primary color test.

- The [two-component fits](fit.txt) use leave-one-out stellar profiles for controls. Each of two shapes per central band received 4,096 artificial inserts at randomized angles, with median bias below 0.004 under matched profiles. These simulations sample brighter stars and do not represent target-specific background contamination. The [local patch test](blindnoise.txt) found offsets that can imitate the companion when blank regions include other sources.
- The [joint comparison](coherent.txt) uses all five central images. It peaks 10° from the prediction. None of 24 common controls matched it. A second check used 252 overlapping positions at the same sky coordinates in each band, avoiding known neighbors. The observed average was 3.65 in normalized contrast units against a largest patch maximum of 2.87. Dropping each band in turn preserves the ordering. This [post-hoc comparison](baseline.txt) reuses much of the same sky. It supplies neither a false-alarm probability nor five independent detections.
- The individual J products share exposures with the combined J image. We retained their lower-quality measurements separately. The [WCS check](wcscheck.txt) verified the predicted direction to within 0.001 pixel. A nearby western star was masked for a sky-background sensitivity check. A wider fit including a southern source gave Z ratios 0.17 and 0.26.

The useful next measurement is spectroscopy that resolves the pair, with a slit following the northern direction and sensitivity to the predicted weaker lines around 8298 and 8135 Å. No evidence here establishes an artificial source.

## Data and replay

ESO public [VIKING survey](https://www.eso.org/sci/observing/phase3/data_releases.html) VISTA/VIRCAM images from program 179.A-2004(M), 5 and 7 March 2016. Nine [cutout URLs and checksums](archive.json) total 18,682,560 bytes. The control list comes from the [KiDS test](../spectra/sample.csv). Run `sh replay.sh` with Python 3.13.17, NumPy 2.5.5, SciPy 1.18.1 and Astropy 8.0.3. Include the original cache path to regenerate all 49-pixel stamps and check WCS. The optional retrieval script is `fetch.py` with requests and the optional chart script is `chart.py` with Matplotlib 3.11.2.
