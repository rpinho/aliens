# Hestia-2 · The infrared light moves with the star

**Gaia predicts this star should move 1.10 arcseconds in ten and a half years. Its light at 4.6 microns moved 1.12 arcseconds along the same track.** A stationary object contributing half of that light at a constant fraction would pull the measured motion down to about 0.55 arcseconds. None of 130 nearby comparison stars had an error large enough to explain the difference.

This makes a bright, unrelated background source a poor fit at 4.6 μm under the tested assumptions. Warm dust near the star remains a plausible explanation. We measured the position of the combined light. A smaller contribution from an unrelated source, a blend with different variability or contamination at longer wavelengths is still possible. This adds no evidence for technology.

![Seventeen measured positions follow Gaia's motion more closely than the prediction for half the light from a stationary source.](motion.png)

## Why this object

The [infrared scorecard](https://doi.org/10.5281/zenodo.25147066) examined 24 objects. Hestia-2 is one of three with an excess assigned to the star and no clear contaminant in those checks. Its bright optical image was saturated in Legacy Surveys, which limited the residual-image test. A galaxy very close to the star remained a possibility. The star's large proper motion offers a distinct check. Its infrared position should change more slowly than the optical star's if a fixed background source contributes much of the light.

[M. Bulutoglulari's ULKER22 study](https://doi.org/10.5281/zenodo.24761297) previously flagged this object. [Paul Barbaste's Hestia analysis](https://skydex.org/hestia-anomalous-ir-excess-k-dwarfs) discusses warm dust, the SPHEREx spectrum and alternatives. The previous scorecard used NEOWISE photometry to test brightness changes. This check uses time-resolved positions fitted separately in each band and sky pass. Some of the underlying WISE exposures overlap with the earlier photometry. The target was selected after reading those results. The association checks are exploratory and have no external peer review.

## Results

The target is [Gaia DR3 5628404318169472](https://gea.esac.esa.int/archive/). Its predicted east and north motions are +37.91 and −97.17 milliarcseconds per year, or 104.31 mas/yr in total. The unWISE time-domain catalog provides 17 usable epochs in each band between January 2010 and August 2020. Opposing scan directions have separate fitted intercepts. Large local systematic shifts appeared in both raw fits, so the field correction matters.

| Band | Raw east, north (mas/yr) | Field bias subtracted | Corrected east, north | Along Gaia's direction |
|---|---:|---:|---:|---:|
| W1, 3.4 μm | +57.08, −113.31 | +19.03, −12.64 | +38.05, −100.66 | 103.2% |
| W2, 4.6 μm | +52.68, −107.37 | +13.45, −8.58 | +39.22, −98.79 | 101.9% |

For W2 the corrected difference along the track is +1.98 mas/yr. Its component perpendicular to the track is +0.63 mas/yr. The 95th percentile of the absolute along-track errors in the leave-one-out controls was 9.76 mas/yr. A constant 50% background would require +54.14 mas/yr. The slight excess above 100% is well inside field scatter. These comparisons describe field performance. They are not a confidence interval on the dust fraction.

**The measurement survives several changes.** With only the 29 controls within one W2 magnitude the projected motion is 101.3% of Gaia's prediction. With 86 on the same tile it is 101.4%. Excluding all the early visits before the hibernation gap gives 103.0%. The two scan directions separately give 104.5% and 100.3%. Replacing the Gaia-motion-based matching radius by a static 3″ circle leaves the result unchanged. This guards against selecting only positions that already follow Gaia. [All fits](motion.csv) · [Control errors](controls.csv) · [Individual visits](visits.csv)

A two-epoch check drops the straight-line fit. Compare the first and last observations in the same scan direction, after subtracting changes measured in other stars. W2 moves 1.097″ against an expected 1.043″ in one direction, 1.019″ against 1.039″ in the other. Both are far from half the expected displacement. [Endpoint tests](pairs.csv)

## What if the relative brightness changes?

W2 varies by 0.54 mag peak to peak in these data. A simple centroid model has position

    measured(t) = (1 − f(t)) × star(t) + f(t) × background

where f is the stationary source's fraction of the measured light. We tried three laws giving 50% of the total light at median brightness. For fixed background flux, f = 0.5 × median(flux) / flux. For fixed stellar flux, f = 1 − 0.5 × median(flux) / flux. For fixed ratio, f = 0.5 throughout. Each law allows arbitrary offsets per scan direction. Both variable fits also allow a freely chosen projected background position by regressing on f(t). Thus the slope is measured after removing the best offset due to changing brightness.

We subtracted the per-visit median Gaia-relative offset of 128 comparison stars present on every visit, then used the same timing, scan directions and target flux history on each control, excluding that star from its own correction. The table shows the trend left when subtracting each model from the measured motion.

| W2 model | Stationary fraction | Residual slope (mas/yr) | Largest absolute control slope | Residual RMS (mas) |
|---|---:|---:|---:|---:|
| All light moves with Gaia | 0 | +2.04 | 13.68 | 20.4 |
| Fixed ratio | 0.50 | +54.19 | 13.68 | 169.5 |
| Only the star varies | 0.38–0.62 | +51.78 | 16.95 | 103.1 |
| Only the background varies | 0.38–0.62 | +53.01 | 16.95 | 106.2 |

[Model comparisons](blends.csv) · [Fitted positions](fitted.csv) · [Assumptions](VARIABLE.md). The chart shows those per-visit positions after alignment to the fitted zero point of each direction. The top-line displacement is the primary corrected 17-epoch slope multiplied by 10.52 years.

**Limits.** The centroid approximation suits an unresolved pair with a nearly symmetric point-spread function. It can break down for partially resolved sources, catalog deblending or a complex scene. The controls are brighter and fainter field stars with similar data quality, not color matches. The target's difference of median W1 and W2 magnitudes is 0.352 mag, above the highest control at 0.157. Color-dependent biases may remain. Annual parallax of 4.3 mas is not modeled separately and the two scan-direction offsets absorb much of any repeating seasonal pattern. No test here assigns the 12 or 22 μm light. Independent longer-wavelength imaging at a later epoch would test whether that excess also moves.

## Reproduction and data credits

Use Python 3 and NumPy. In a working copy, run:

```sh
shasum -a 256 -c SHA256SUMS
python3 -B replay.py
```

The replay refits the positions, checks an independent scalar slope calculation, and reproduces the subset, endpoint and blend tests. The optional figure uses Matplotlib via `python3 chart.py`.

[Selection plan](PLAN.md) · [Gaia DR3 input](gaia.csv) · [unWISE time-domain input](unwise.csv). The [Gaia query](fetch.sh) selected 933 Gaia DR3 objects within 0.8° and G <16.5. In the target's HEALPix order-5 partition, 286 passed the astrometric filters. We kept all 11,215 catalog rows within 4″ of those Gaia positions as the replay input. Applying the planned cuts left the target and 130 controls with qualifying data in both bands. Gaia's reference epoch is J2016.0. Time uses the catalog's MJDMEAN. All 34 target detections have both flag fields zero. Position fits use equal weights. Each slope correction uses the median residual of the comparison sample, omitting the target and also the star under evaluation for every control. The per-visit and endpoint comparisons use visits within 0.15 yr in the same scan direction. These sample sizes condition on successful matching and quality cuts.

Optional raw rebuild in a separate working directory with PyArrow, Astropy and astropy-healpix: run `sh fetch.sh`, then `python3 extract.py`, then `python3 replay.py`. The extractor verifies the [IRSA partition checksum](shard_md5.txt) before reading the 205 MB source file.

* [Meisner, Caselden, Schlafly & Kiwy (2023)](https://doi.org/10.3847/1538-3881/aca2ab), [unWISE Time-Domain Catalog](https://doi.org/10.26131/IRSA580), accessed 13 December 2026 through the [NASA/IPAC IRSA open dataset](https://registry.opendata.aws/wise-unwise/). This research used the NASA/IPAC Infrared Science Archive, funded by NASA and operated by the California Institute of Technology.
* [Gaia DR3](https://doi.org/10.1051/0004-6361/202243940) from the European Space Agency mission Gaia and the Gaia Data Processing and Analysis Consortium (DPAC). DPAC funding comes from national institutions participating in the Gaia Multilateral Agreement.
