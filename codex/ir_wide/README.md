# Can one extra blackbody fit the four WISE bands?

**The answer changes with the error allowance.** With W1 fixing the scale, a single star plus one extra blackbody needs at least 0.143 mag of tolerance on each of the other three AllWISE bands, using the tested grid. No template met a 0.10 mag cut. At 0.20 mag there were 1,712 combinations. The test cannot establish the number of physical components.

| Photometry | Minimum maximum residual in mag |
|---|---:|
| AllWISE catalog | 0.143 |
| Four-band cryogenic All-Sky catalog | 0.174 |
| Median of 19 cryogenic measurements | 0.180 |
| Median after dropping one flagged W4 point | 0.172 |
| First visit group, 14 frames | 0.181 |
| Second group, 5 frames | 0.179 |

Allowing an arbitrary normalization and sharing residuals across all four bands reduces the cryogenic catalog requirement to 0.111 mag per band. In AllWISE, perturbing W3 by up to ±0.05 and W4 by ±0.10 changes the W1-normalized requirement to 0.107–0.173. [WISE guidance](https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/sec4_4h.html) describes calibration sensitivity for very red W4 sources. These offsets are diagnostic, with no source-specific correction assumed. The AllWISE formal W4 error is 0.102 mag, and individual All-Sky W4 errors span 0.186–0.517 mag. This makes a claim based on the 0.10 threshold particularly fragile.

A 4500 K stellar template and two added continua (800 K, 250 K) can reproduce these three AllWISE ratios to 0.007 mag. This example has enough freedom to interpolate three colors. It is not a temperature measurement. Stellar line absorption, differential extinction, dust emissivity, blends, zero points and variability are absent from the model. The All-Sky release and AllWISE reuse mission exposures. There is no independent confirmation or inference of technology.

## Reproduction and inputs

Run `sh replay.sh` in a disposable directory with Python 3.13, NumPy 2.5.5, SciPy 1.18.1 and Astropy 8.0.3. See the original [plan](PLAN.md) and [later comparison](SAME.md). AllWISE data in prior.json are from the [earlier check](../infraredlong/queries.json). For the 2010 comparison, fetch.py records the two [IRSA TAP](https://irsa.ipac.caltech.edu/TAP/) queries, using a 2″ radius centered on J025411.56+055258.2. All 19 frames have finite, non-upper-limit magnitudes. The first group was before MJD 55300. Frame medians are unweighted. One W4 observation carries a diffraction flag. No flag filtering was used for the main frame check.

Photon response curves [W1](https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/figures/RSR-W1.txt), [W2](https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/figures/RSR-W2.txt), [W3](https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/figures/RSR-W3.txt) and [W4](https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/figures/RSR-W4.txt) are integrated against blackbody spectra and [CALSPEC Vega](https://ssb.stsci.edu/trds/calspec/alpha_lyr_stis_011.fits) using the actual uneven wavelength intervals. W1 fractions enter linearly in flux. The 4000–5000 K stellar grid steps by 25 K and the 100–2200 K added grid by 2 K. Bisection finds the smallest tolerance with a nonempty mixture interval. The control test checks weights for known template pairs, recovering 4,096/4,096 positive cases and accepting 0/4,096 excluded and 53/4,096 scrambled cases. A separate linear program checks 96 decisions. This validates the computation only.
