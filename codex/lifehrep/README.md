# Two skipped infrared exposures preserve the Hestia-2 discrepancy

**Dropping the original exposure no longer removes the tension with the slow dust model.** Two public 2 μm detector frames were missing from the earlier sample because the original retrieval took every other frame. Both add measurements at the same times as existing ~4.8 μm images. They bracket the earlier leverage point by 129 seconds on each side. They are separate readouts of one short visit and share instrumental calibration. There is no evidence here for alien life or technology. Private.

## Scorecard

The earlier [SPHEREx](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/results.html) analysis ir_broad/fetch.py used the first, third, fifth and subsequent alternate D3 frames in time order. This study downloaded _2 and _4 of observation group 2026W05_2A_0041 on January 29 2026. All four D6 companion frames and _1 and _3 of D3 came from the prior archive. D6 _1 did not pass the common quality and fit checks. Every other target stamp did. Timing, hashes and photometry are in raw.json, candidate.csv and localtest.py.

| Frame | D3 / D6 wavelength in μm | Red ratio relative to local controls, aperture / profile | Minimum g at L=0.25, aperture |
|---|---|---|---|
| 2, new D3 | 2.122 / 4.800 | 2.76 / 3.07 | 14.932 |
| 3, original | 2.172 / 4.835 | 2.87 / 2.88 | 15.249 |
| 4, new D3 | 2.222 / 4.870 | 2.94 / 3.00 | 15.459 |

The color ratio is D6/D3 relative to a 4500 K continuum evaluated at each star's wavelengths, divided by the training-star median. The third column is not an absolute flux calibration. The last column uses the set of thermal shapes admitted by 53 pairs after swapping in the indicated frame and imposes the single-frame limit on the optical flux, with a factor of 1.25 infrared tolerance. The [ZTF](https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?POS=43.548375,5.88245&WHERE=obsjd%3E2460880) measurement at MJD 61070.128044, ~11.2 hours later, has zero-point adjusted g=14.350. Its smaller magnitude means it was **brighter** than each of these bounds allows. The earlier lifehmid study checked the sign independently in linear flux units.

### What can fit the two optical measurements?

We use the same 87 blackbody temperatures and five [Gordon extinction laws](https://doi.org/10.3847/1538-4357/accb59) as lifehmid. L limits the absolute change per day separately in E(B−V) and natural-log normalization. The two units are weighted equally by assumption. A linear program bounds the slowest viable path through the original 52 other infrared pairs, the indicated set of January pairs and two separate g and r ZTF observations. Each optical band has ±0.10 mag tolerance. At each time, synthetic PS1 magnitudes are mapped into the observed system with the respective ZTF color coefficient. Values below bracket the numerical minimum, with rounding to three decimals. The upper endpoint corresponds to a feasible path, the lower to a conservative relaxation of the optical response. These are not confidence intervals.

| Infrared inputs | Aperture 1.25 | Profile 1.25 | Aperture 1.30 | Profile 1.30 |
|---|---|---|---|---|
| Original only | 0.535–0.567 | 0.423–0.453 | 0.287–0.317 | 0.176–0.205 |
| New 2 alone | 0.436–0.466 | 0.580–0.612 | 0.201–0.230 | 0.343–0.374 |
| New 4 alone | 0.606–0.638 | 0.551–0.584 | 0.343–0.375 | 0.289–0.320 |
| Both new, original removed | 0.606–0.638 | 0.690–0.723 | 0.343–0.375 | 0.455–0.487 |
| All three | 0.607–0.639 | 0.690–0.723 | 0.359–0.390 | 0.455–0.487 |

The cap L=0.25 is an example. It has no established physical status. Both new exposures together challenge that cap even at the wider factor and with either extraction. Frame 2 alone with the wider tolerance and aperture photometry would permit it. All tests admit faster histories. A single instantaneously continuous source spectrum or a source with a different thermal distribution is outside these model tests. Flat-field or wavelength calibration shared across the four minutes, correlated flux losses, blends, non-blackbody optical spectra and other components can all affect the interpretation.

## Checks and failures

Local calibration failed the first gate. The aperture estimator alone produced one false trigger in 22 validation objects on frame 4, or 4.66% of 8,192 resampled draws. The named source was still masked. NEWFIELD.md preregistered a different detector requiring both aperture and effective-PSF measurements to exceed 1.5×. We retrieved the four original full detector images for frames 2 and 4 and verified the corresponding cutout science, variance and flags planes exactly. A +1.2° declination patch fell beyond the detector. A Gaia DR3 selection covered the full images instead, excluding the original source list and a central 0.77° radius. Disjoint stars in the same images provide independent validation objects but share image errors.

* Frame 2 had one joint false hit among 227 held-out stars. Frame 4 had zero among 222. In 8,192 resamples per frame, joint recovery of a 2× ratio was 98.63% and 97.90%. Sign and scrambled association controls are in validation_gate.csv. The injected change multiplies the measured ratio, so this verifies the color classifier rather than absolute calibration. A 1% false alarm probability has not been established with certainty.
* The outer training set gives 3.04 and 3.16 for the two new aperture estimates, versus 3.27 and 3.09 for the profiles. The local and outer normalizations differ. The difference cautions against overinterpreting the 1.25 and 1.30 calibration examples. The local aperture failure remains in control.csv. Selection spans the same detector fields but different exact wavelengths.
* checked.py verifies both new detector identities, earlier archive hashes, timing, validation separation, the original failed gate and the central historical bound. bridgecheck.py directly integrates both optical curves and rechecks all twenty feasible histories against every input and the parameter limits. See models.csv, paths.csv, single.csv and contrast.csv.

## Next falsifier and reproduction

A common systematic between D3 and D6 could survive every same-visit test. Quantify the smallest relative calibration change that permits L≤0.25 over the entire visit and compare it to externally calibrated detector uncertainties. A different instrument sampling the same optical and infrared spectral ranges simultaneously, or an independently calibrated spectrum resolving components, would be more discriminating than another isolated measurement.

Run sh replay.sh /absolute/path/to/private with requirements.txt. The private directory contains eight cutouts and four complete detector files. raw.json and far.json contain the [NASA/IPAC IRSA](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-releases/) addresses and SHA-256 hashes. obtain.py and second.py are retrieval recipes. The D6 hashes match the 1.07° outerfits archive rather than the earlier small stamps. PLAN.md, LOCK.md and NEWFIELD.md record the sequence. The new held-out controls in larger.csv came from [ESA Gaia DR3](https://gea.esac.esa.int/tap-server/tap/sync), and previous inputs and calibration are retained from lifehmid. SVO [PS1 profiles](https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=PAN-STARRS/PS1.g), SPHEREx and ZTF data are used here independently of the missions.
