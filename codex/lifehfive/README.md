# A frozen two-component spectrum predicts five summer i observations

Hestia-2, private. The static 4500 K atmosphere plus 1150 K continuum from lifehphys 8fc5994d, including its exact normalization and attenuation, predicts all five [ZTF](https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?POS=43.548375,5.88245&WHERE=obsjd%3E2460880) i measurements within ±0.10 mag **without refitting**. The largest deviation is 0.0892 mag against the PSF catalog or 0.0637 against independent apertures on the same exposures. All five deviations have the same sign. A systematically faint model or shared calibration error remains possible. This check cannot identify the source of excess light. It supplies no evidence of technology.

## Scorecard

| MJD | Minutes from closest SPHEREx pair | i observed | i predicted | Model minus data |
|---:|---:|---:|---:|---:|
| 61248.43228 | 994 | 13.104 | 13.117 | +0.013 |
| 61251.46832 | 36.76 | 13.029 | 13.119 | +0.089 |
| 61254.46435 | 27.14 | 13.056 | 13.117 | +0.061 |
| 61256.46743 | 1392 | 13.049 | 13.116 | +0.068 |
| 61260.48118 | 447 | 13.083 | 13.117 | +0.034 |

The last i observation and its contrast against the other four visits were known from lifehseason. None of these measurements entered the prior example's fit. The quoted i magnitude is instrumental plus zero point. The prediction uses [ZTF equation 2](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_pipelines_deliverables.pdf) and [SVO PS1](https://svo2.cab.inta-csic.es/theory/fps/) responses to compute i − C(r−i) with the exposure-specific color term. Omitting this term raises the worst residual to 0.151 mag. Each visit used uniquely matched, unflagged PSF measurements, and 5-pixel apertures with 9–13 pixel sky annuli. Optical errors range from 0.026 to 0.040 mag, zero-point rms 0.021 to 0.043. The ±0.10 tolerance is deliberately wider. Rotating each date against the others gave zero detections at a 0.4 mag threshold and 100% recovery of ±0.8 mag shifts in 8,192 resamples per method and date. There are only 68 and 13 held-out reference stars. This gate detects gross errors. It has little power against a common offset.

### Does the single thermal model fail without Aug 8?

**No.** Keeping every one of 24 later-summer [SPHEREx](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-releases/) pairs but dropping just the final optical point permits a single thermal source, variable normalization and variable [Gordon et al.](https://doi.org/10.3847/1538-4357/accb59) extinction, with parameter changes ≤0.25 per day each. This remains true under all 24 combinations of infrared and optical methods and tolerances. At the closest 27-minute interval, 108 aperture shapes or 177 profile shapes can meet that i point plus all infrared observations with factor 1.25 and ±0.10 mag. The joint i test and the Aug 8 i result alone give identical feasibility verdicts with the PSF magnitudes. At factor 1.25 all five visits together fail for both infrared methods. At 1.30 they fit with ±0.25 mag. With ±0.10, only infrared aperture extraction fits. The cap is illustrative and the spectral grid finite. Even a successful match does not show that a blackbody is a good physical description.

To verify, run sh replay.sh /absolute/path/to/lifehseason/private with requirements.txt. This reuses the i science cutouts and PSF files for lifehseason 0aff558c, their checksums in opt.json, and reduced measurements supplied there. The frozen [ATLAS9](https://ssb.stsci.edu/trds/grid/ck04models/ckp00/ckp00_4500.fits) atmosphere and synthetic comparison photometry are from lifehphys. verify.py checks independent integration, including trapezoid endpoints. joint.py uses adaptive linear optical bounds and verifies every accepted solution in direct band-integrated flux units. two.py propagates independent polygons to each date. This separate i analysis leaves the unsuccessful earlier g/r classifier closed.

A major unresolved challenge is the 2010 W1/W2 mismatch. Compare the static example to the full historical sequence and determine whether normalizing one variable warm component suffices or its shape must also change. A spectrum resolving the source and neighbors would help discriminate variable blends.
