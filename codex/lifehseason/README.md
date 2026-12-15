# The infrared color persists in two summers

Nine newly extracted [SPHEREx](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-releases/) D3 exposures paired with previously measured D6 data confirm a very red color for Gaia DR3 5628404318169472. An independently timed [ZTF](https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?POS=43.548375,5.88245&WHERE=obsjd%3E2460880) image also challenges one slow model without using any January 2026 measurements. This remains a conditional test. No cause identified, no evidence of technology. Private.

## Scorecard

| Period | New pairs | Field references | D6/D3 relative to field, aperture | Profile |
|---|---:|---:|---:|---:|
| August 2025 | 5 | 37 | 2.81 | 2.87 |
| August 2026 | 4 | 60 | 2.96 | 2.92 |

The previous D3 search subsampled frames. We used omitted summer D3 matches for accepted D6 wavelengths in 4.67–5.00 μm. All nine D6 re-extractions agree with prior measurements within 0.001%. Normalization divides each pair by a 4500 K reference at its wavelengths, then compares the geometric mean to the field median. These factors describe the color relative to controls, not total luminosity. The D6 photons and earlier broad results were known. Synthetic 2× changes passed both methods on every one of 8,192 resampled leave-one-out reference draws per season, with zero flags on original, reversed and shuffled controls. Repeated draws do not create independent stars. Both methods use the same images.

### A second optical timing challenge

At MJD 61260.48118, 7.56 hours before the new 2.109/4.791 μm pair, ZTF recorded i = **13.083** (instrumental plus zero point). The effective-PSF catalog and independent aperture give shifts of +0.029 and −0.005 mag from four earlier i visits after local median correction. The catalog error and frame zero-point rms are 0.040 and 0.043 mag. Thirteen held-out stars had absolute PSF and aperture shifts ≤0.095 mag after centering on thirteen other stars, with no false hits at 0.4 mag and 100% recovery of ±0.8 mag. The test has little power to rule out smaller systematics.

We asked whether one fixed-temperature thermal spectrum behind variable [Gordon et al. dust](https://doi.org/10.3847/1538-4357/accb59) could fit all 24 paired infrared observations in the later summer and the i measurement. Each day's change in E(B−V) and natural-log normalization must separately remain within 0.25. This cap is illustrative. We test 87 temperatures, five extinction laws and continuous E(B−V) from 0 to 3, at each time. Synthetic PS1 i and r use [SVO profiles](https://svo2.cab.inta-csic.es/theory/fps/) and the [ZTF Eq. 2](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_pipelines_deliverables.pdf) mapping i − 0.19209(r−i) at the optical epoch. Values below are lower bounds on the magnitude. Smaller means brighter.

| Extraction and per-band tolerance | Feasible infrared shapes | Required i | Shapes also within ±0.10 / ±0.25 mag |
|---|---:|---:|---:|
| Aperture ×1.25 | 242 | ≥13.5028 | 0 / 0 |
| Profile ×1.25 | 250 | ≥13.6253 | 0 / 0 |
| Aperture ×1.30 | 266 | ≥13.0913 | 10 / 43 |
| Profile ×1.30 | 277 | ≥13.2072 | 0 / 14 |

At ×1.25, measured flux is at least 1.47 or 1.64 times the maximum under these assumptions. The single new pair alone allows the profile solution even at ±0.10. The stronger result comes from joining exposures. In particular, removing all four new summer 2026 D3 frames leaves the exact same magnitude bounds, while removing the entire three-pair cluster on MJD 61260 admits 25 and 91 shapes within ±0.10 at ×1.25. The new optical information and older cluster drive the timing result. Adding summer 2025 for 45 pairs total leaves the yes/no verdict unchanged. The wider infrared tolerance and ±0.25 allow slow solutions for both measurements. Dropping the ZTF color transformation changes some verdicts in models.csv. A mismatched atmospheric spectrum, unresolved components, chromatic response errors or faster changes could matter. There is no validated physical speed limit.

## Verification and falsifiers

solve.py intersects conservative piecewise linear optical envelopes with the infrared and timing constraints. verify.py verifies 20 feasible paths directly in flux units. projection.py independently propagates two-dimensional convex polygons from both directions to the ZTF epoch. It checks all 16 full later-summer cases against the linear-program verdicts and runs clustered and single-frame deletions. The projection grid interpolation error is bounded by the variance limit on the second derivative of a weighted log flux. In projection.csv, mismatch is a signed gap with negative values denoting overlap on at least one shape.

Run sh replay.sh /absolute/path/to/private with requirements.txt. The 210 MB private directory has the nine new D3 and nine earlier D6 cutouts plus five ZTF catalog and image pairs. get.py is the retrieval recipe, raw.json and opt.json give URLs and SHA-256 hashes. Existing products in lifehrep d332f52b, lifehmid b2d1ed51 and [IRSA](https://irsa.ipac.caltech.edu/) supply public exposure metadata, earlier reduced data and controls. This is a new i-band temporal comparison. The failed four-band g/r classifier in ir_simultaneous stays closed. Earlier ground g timings were not close to the critical Aug 8 exposures. No claims based on simultaneous g/r. Further falsifier is a joint analysis of all five i epochs, especially Aug 2 within 27 minutes of a 1.51 and 4.29 μm exposure. A single optical measurement cannot require rapid variations when the true source spectrum is uncertain.

A numerical audit corrected trapezoidal endpoint weights in the i and r grid. The four tabulated full-data magnitude bounds changed by less than one millionth of a magnitude. All 48 feasibility verdicts were unchanged. verify.py now separately checks exact quadrature on the grid.
