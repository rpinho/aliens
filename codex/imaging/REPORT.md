# A red neighbor in the 8378 Å field

**The 8378 Å feature has the clearest imaging counterpart.** A faint extended object sits 1.26 arcsec north of the Gaia source. Its colors are consistent with a galaxy near the proposed [O III] redshift, and the center of the combined light shifts toward it in the red. Enough of its light could reach the DESI fiber to matter. Imaging cannot say which object emitted the line.

| Field | Offset evidence in DR10 | Imaging interpretation |
|---|---|---|
| 8378.4 Å | 0.097″ shift from g to z. None of 48 isolated controls shifts as far with 0.85″ weighting. | Strongest evidence for a blend. The northern neighbor is a concrete source to test at z ≈ 0.673. |
| 8012 Å | 0.025″ shift. 23/48 controls shift at least as far. | Two extended objects are visible 2.28″ and 2.74″ away. Their colors allow z ≈ 0.600, but fiber coupling is weak. |
| 7847.2 Å | 0.077″ shift. 45/48 faint comparison objects shift at least as far. | One extended target. Its broad photometric redshift raises a competing [O II] interpretation. Bright-star contamination makes the photometry unreliable. |

![Differential centers of light and photometric redshift intervals](imaging.png)

The left panel uses milliarcseconds and removes the median control displacement. The dashed line marks direction only. In the right panel each orange mark is a spectral hypothesis. The teal intervals are the catalog's central 68% and 95% photometric ranges. A photometric estimate for a blended source has systematic uncertainties outside those intervals.

## Why 8378 matters most

Southern DR10 brick 2258p002 contains Gaia point-source model 3971 and exponential model 3973 (RA 225.88124592°, Dec +0.13677893°). The neighbor is +0.184″ east and +1.250″ north, with fitted radius 0.50″. Its flux relative to the point source rises from about 8% in g to 22% in z. DR9 independently processed much of the same imaging and put it at 1.275″ separation. It was found during iterative source detection in DR10, which makes checks on the original pixels important.

* The measured redward displacement is 0.028″ east and 0.093″ north after control subtraction. The full survey model gives a 0.065″ displacement. DR9 gives 0.094″ in the images. Varying the Gaussian weight from 0.55″ to 1.4″ changes the DR10 control exceedance counts from 1 to 6 of 48. The displacement is aperture dependent. A separate point source 6.06″ away is on the opposite side in the east-west direction.
* Injecting a simple exponential companion with the catalog position, shape and color ratios into comparison images changes the median displacement from 0.030″ to 0.074″. The central 80% spans 0.039–0.106″ at 0.85″ weighting. At 0.55″ the displacement exceeds all 48 injections. This is a sensitivity test, not a precise model fit.
* The [DR10.1 photo-z catalog](https://www.legacysurvey.org/dr10/files/) gives median 0.626 for 3973 with griz and WISE, with 68% range 0.554–0.685. Dropping i shifts the median to 0.508 and 68% range to 0.412–0.625. Both 95% ranges include the line hypothesis at 0.67285. The object lacks a spectroscopic redshift in that catalog. We disregarded photo-zs on Gaia point sources because stars are excluded from the training.
* Among 203 comparison Gaia point sources, 3 have an extended neighbor within 1.264″. None has one there with a griz+WISE 68% interval covering 0.67285. At 3″, 5/203 do. The small radius came from the observed pair. These are local incidence rates, not false-alarm probabilities.

## Why 8012 is less secure

DR10 brick 0121p007 object 314 has two redder neighbors. Round exponential 292 is 2.28″ away, median photo-z 0.686 (68% 0.552–0.865). Exponential 305 is 2.74″ away at RA 12.00485556°, Dec +0.63890257°, median 0.596 (0.371–0.717). The latter's agreement with the proposed redshift 0.59969 looks striking, but the range is broad. In the local sample 3 of 79 Gaia comparison sources have a compatible extended neighbor within 2.745″. Both companions are visible as excess flux in opposite-aperture checks and recur in DR9. Injecting their models together predicts only a 0.027″ median displacement at 0.85″ weighting. The measured shift is ordinary even among isolated controls. Neither resolved object is established as the line source.

### Could that much light get into the fiber?

The [Legacy Surveys aperture model](https://www.legacysurvey.org/dr10/catalogs/) for 1″ Gaussian seeing predicts 0.110 nanomaggy of z-band light from other objects in the 8378 fiber and only 0.0047 in the 8012 fiber. The DESI header seeing indicators are near 1.0–1.2″. For an illustrative 1″ Moffat point-spread function with β=3.5, a 1.5″ diameter aperture, line emission following the observed exponential profile and centered point-source calibration, the inferred rest [O III] equivalent width would be about 60 Å in 8378's neighbor versus 760 Å for object 305 or 2270 Å for 292 alone. In the 1″ Gaussian model the corresponding 8378 value is 89 Å and even **both** 8012 neighbors combined require about 1430 Å. At 1.2″ and β=2.5, the 8012 combined value falls to 233 Å.

This is a scale calculation. It uses fixed-center measured line fluxes, a flat flux-density approximation in z, and [Tractor shape conventions](https://github.com/dstndstn/tractor/blob/main/tractor/ellipses.py). Actual PSF wings, extended emission, calibration, atmospheric dispersion and offsets of line-emitting knots from continuum peaks can change the result materially. A broadband measurement includes any line flux. The calculation helps prioritize spectroscopy. It cannot exclude a nearby galaxy or an unresolved, closer emitter.

## A contrary clue at 7847

DR10 object 2588 in 2319p292 is itself extended (radius 0.84″), with no separate detection closer than 4.61″. The r-band core is broader than all 48 comparison point sources in each release. The g and z measurements show no such clear difference. The target is faint and lies in the halo of β Coronae Borealis. Its [masks](https://www.legacysurvey.org/dr10/bitmasks/) include both MEDIUM and WISE W1. It lacks i coverage.

The grz+WISE estimate is centered at **z = 1.088**, with 68% range 0.655–1.328 and 95% range 0.182–1.585. [O II] at z ≈ 1.105 fits those colors better than Hα at z ≈ 0.195. The latter lies near the edge of the 95% interval. Both remain live hypotheses. The earlier DESI analysis finds several weak companions for Hα, and the line's shape matters for any proposed [O II] pair. The broad, masked imaging result cannot resolve that conflict.

**Decisive measurement.** Center spatially resolved spectroscopy on the 8378 pair first. Separate the northern extended light from the Gaia point source, and test for [O III] near 8378 and 8298 Å, Hβ near 8135 Å and [O II] near 6235 and 6240 Å at one redshift. Use the same strategy for the two 8012 neighbors and the central source. A secure redshift on a neighbor alone still needs a flux and positional match to explain the original DESI signal.
