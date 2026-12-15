# SPHEREx image positions and relative color for Hestia-2

**The D6 photocenter is consistent with the predicted position of Gaia DR3 5628404318169472. The relative spectral tilt is below the preregistered threshold.** This tests one blend geometry. It does not establish co-motion by itself or identify the cause of excess light.

## Measurement

From 56 distinct IRSA DR1 and QR3 images spanning 2025 Aug 5 to 2026 Aug 10, 55 yielded usable stamp geometry and 46 passed quality and reference checks. They span 4.419–5.003 μm, three observing seasons and 41–143 other field stars per accepted image. The median peak signal-to-noise ratio (S/N) was 126.6. The 2016 coordinate chooses the stamp. The centroid on that stamp is fitted independently in x and y. Proper motion is applied only when comparing that measurement with Gaia.

| Free-centroid model | Projected offset from Gaia | Transverse offset | Along-track offset / predicted 2010-to-image motion |
|---|---:|---:|---:|
| Effective point-spread function (primary) | +0.004″ | +0.047″ | +0.0022 |
| Circular Gaussian | −0.054″ | +0.096″ | −0.0318 |

Each reported projection is separately median-combined within and then across seasons. The two components cannot in general be reconstructed from the coordinate medians. A stationary object at the star’s 2010.21 position supplying half of the D6 light would predict about −0.80″ to −0.86″, or −0.5 in the last column. The predefined classification boundary was −0.25. Both estimates land on the stellar side. The 0.058″ shift between models cautions against interpreting the smallest digits. Different sky angles, close neighbors or a wavelength-dependent flux fraction can defeat this comparison.

The primary red/blue relative signal ratio was **1.140** for 19 points at 4.75–4.99 μm and 18 points at 4.43–4.66 μm. Seasonal ratios were 1.125, 1.135 and 1.106, each using its own bin medians. The pooled ratio exceeds all 95 controls (maximum 1.097), but falls short of the frozen 1.18 threshold. No positive color classification. The controls are selected by measurement quality and isolation, without matching photospheric spectral type. A narrow baseline has low sensitivity. In the illustrative 4500 K star model, adding an equal share of blue-bin light from a 450 K blackbody gives 94.2% recovery, falling to 20.3% at 600 K and 2.36% at 800 K. These are power examples using field scatter, not fitted temperatures.

## Decisions and failures

1. The original 0.45° cutout experiment failed before the target was measured. Both models misclassified 3/43 stars. The effective PSF also missed the 0.40″ projected-error 90th-percentile limit at 0.407″. The linked color result stayed closed. Root-level files retain that failure.
2. All three failures were optically faint (G>15). A second test used 1.07° cutouts of the same exposures, a disjoint outer set of stars, higher S/N and balanced seasons. The new thresholds and alternate were frozen in outer/PLAN.md. This trial is conditioned on lessons from the first. Neither the archive nor the processing systematics are independent between trials.
3. Of 628 potential outer stars, 95 passed per estimator. Effective PSF and Gaussian had projected absolute-error 90th percentiles 0.165″ and 0.189″, with 2/95 and 1/95 false flags. Even under independent sampling, exact one-sided 95% upper limits for those rates are 6.48% and 4.90%. The 10,000 empirical half-shift draws per estimator recovered 97.68%. The 95 colors showed 4.93% absolute deviation at the 90th percentile and all 10,000 draws injected with +35% tilt passed.
4. In 3,000 distinct synthetic cases per geometry the aligned 1.65″ half blends all passed. At random angles only 33.2% and 33.6% passed. At 0.5″ separation the rates were 0% and 2.03%. Imposing a common −0.5″ distortion on unblended stars caused 99.93% and 86.97% false flags. Simulated S/N is lower than the measured S/N, though 21 real comparison stars exceeded 80. See ADVERSARY.md for the limits.

## Replay

From this folder use `PY=/absolute/path/to/python ./replay.sh` with Python 3.13.17 and requirements.txt. The two PLAN.md files, CSVs, decision.json files, compressed detector stamps, metadata and local PSFs are included. The scripts rerun fits and simulations offline. SOURCES.md gives archival retrieval and attribution. See outer/holdout_summary.csv, outer/holdout_seasons.csv, outer/gate.csv and outer/illustrative_power.csv for detailed numbers. The two gate decisions must be empty in the first trial, then epsf, color and gaussian in the second.

Local preregistration sequence was bce308b and 5656a3f, first failure 6ab51ef, outer freeze 8b979ce and 76a2139, then control seal 5f980cc before target extraction. The files are for private review.
