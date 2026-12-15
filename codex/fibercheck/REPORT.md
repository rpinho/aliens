# Does the 8378 Å line behave like light from the northern neighbor?

**The two visits cannot locate the source.** Their main-line brightness changed in the opposite direction from the nominal prediction for the nearby galaxy. The disagreement is modest, and a small change in where the light falls in the fiber can erase it. The galaxy remains a testable possibility.

## Test

The [imaging analysis](../imaging/REPORT.md) places an extended object 0.184 arcsec east and 1.250 arcsec north of the catalogued point source. I used the two fiber positions reported for the spectra and the seeing estimates of 1.06 and 1.19 arcsec. I modeled a [1.5 arcsec diameter fiber](https://data.desi.lbl.gov/doc/releases/dr1/vac/stellar-reddening/) and compared the response at the neighbor to that for a point source at the star. Dividing each line by its nearby continuum approximately cancels common exposure calibration if the star dominates that continuum.

The two exposures are compared in order 124142 divided by 124035. That is the order of the brighter line first, independent of calendar order. These fitted strengths use the 30.43 km/s velocity dispersion from [the oxygen profile fit](../oxygen/REPORT.md). This changes the absolute amplitudes relative to an unresolved-line fit.

| Quantity | Result |
|---|---:|
| Measured line strength ratio after continuum normalization | 1.37 |
| On-star point source, expected ratio | 1.00 |
| Point emitter at neighbor center, expected ratio | 0.93 |
| Circular exponential emitter there, expected ratio | 0.96 |

The last two entries assume a Moffat point spread function with β = 3.5. The extended calculation uses a half-light radius of 0.502 arcsec. Gaussian and alternative Moffat shapes predict 0.90–0.96. The main-line mismatch divided by its propagated line errors is 1.78 for the on-star model and 2.01–2.20 for the nominal neighbor models. This ignores continuum uncertainty and instrumental systematics. Changing the assumed northward placement by +0.05 arcsec on one visit and −0.05 on the other brings the compact neighbor prediction to 1.20. These are sensitivity choices, not measured pointing corrections.

Five other features, excluding the masked 8298 Å line, weakly pull the other way. The summed squared residual for those five is 7.09 on-star and 6.52 for the compact neighbor. Two nearby features share pixels. No probability or model odds are assigned. The seeing at the exact line wavelength, residual dispersion, aperture centering, actual line-emission profile and continuum mix remain uncertain. The result is exploratory and reuses both visits.

## Replay

Run `python3 check.py` with NumPy and SciPy alongside the desi and imaging folders. The stored [line fits](amplitudes.csv) use a local slope and intercept and the DESI resolution matrices. The clipped continuum uses pixels 25–120 Å from each line. The two close [O II] peaks are fitted together. [Aperture variants](ratio.csv) vary source extent, seeing, placement and profile shape. A grid-spacing check repeats the two principal integrations at twice the sampling density. Spatially resolved spectroscopy could separate the two objects directly.
