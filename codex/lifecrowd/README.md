# Tabby's Star and the eight-sign test

**The original impression of uniqueness fails.** In a larger control sample, nine other stars matched all eight brightness directions with the old procedure. One matches the target to 0.067 in Gaia G and 0.010 in BP−RP and has all 32 images. Changing the reference stars or the order of the medians breaks the target's own match. The known TESS dip is robust in these checks. The simultaneous ground data do not identify its source.

Private retrospective stress test. No new claim of a planet, recurrence or technology. The earlier study and its results were known. No edits to lifenext. Local history contains PLAN 214afaa before new measurements, PLAN_ADD 9ba11ab after seeing deep Gaia positions, FACTOR 325d008 after the new estimator disagreed, ASTROMETRY 22f3278 before ground centroid measurements. These are local locks, with no external registration.

## Can unrelated stars reproduce the signs?

[Madurga-Favieres et al. (2026)](https://academic.oup.com/mnras/article/550/3/stag1273/8725767) set the epoch BJD TDB 2458730.164 at Tabby's Star, TIC 185336364. On 2019 Sep 3 UTC there are two visits from McDonald and two later from Tenerife, with four frames per filter per visit. TESS dimmed in the first interval and brightened in the second. This defines four expected signs in order g′, r′ in Texas, g′, r′ in Tenerife. The two ground radii 7 and 10 pixels share most of the same photons. All eight signs for a given **source ID** must agree. This is one correlated test. The TESS observations are broadband. The labels g′ and r′ on TESS refer only to sampling at the ground exposure times.

From 3,887 DR3 catalog entries brighter than G=19 in 0.225°, 609 have G<16. The original bright-isolation requirement >9″ gives 563 possible non-target comparisons, including 14 strict and 60 broad by brightness and color. After the multi-window quality requirement, 341 remain. We require a matched detection within 1.5″, flag zero, peak below 90% saturation, no bad aperture pixels, center movement under 2 px, three usable exposures out of each four in both apertures and complete coverage of all eight visits by filter. The full alternative demands every frame. Complete-case selection can favor bright stars.

rerank.py independently reconstructs the previous calibration by selecting the 15 stable references per telescope, band and radius using a smaller Gaia catalog and baseline Sep 1–6 outside ±0.6 d. It excludes each test star throughout reference ranking, excludes the target, subtracts each exposure's median reference offset from negative log count rate and then compares visit medians. It reproduces **all 48 original source/aperture rows within 10⁻⁹**. The test sample expands to new stars, so the old strict quality and reference-selection criteria are preserved for the references and relaxed as specified above for the comparison pool.

| Comparison group | All eight signs, ≥3/4 | All eight signs, complete | Closer joint RMS than target, ≥3/4 |
|---|---:|---:|---:|
| Within 1 G and 0.5 BP−RP | 2/11 | 1/10 | 0/11 |
| Within 2 G and 0.85 BP−RP | 6/44 | 4/40 | 0/44 |
| All | 9/341 | 6/306 | 0/341 |

The most closely matched complete counterexample, Gaia DR3 2081873555787623936, has G 11.692 and BP−RP 0.766 compared with 11.759 and 0.776. A fainter star is 2.70″ away, compared with 1.95″ for Tabby's Star. Applying 9″ separation down to G=19 excludes **both** these sources. Retaining the target by exception, the old method still yields 7/228 other sign matches, 1/10 strict, with the ≥3/4 rule. At 12″ to G<19 no strict hit remains among seven controls. Differential measurement, field selection and neighbors matter. These frequencies are descriptive and cannot be converted into a probability of a particular astrophysical origin.

## Why did the sign result change?

The newly locked primary estimate takes the median of the reference stars' visit changes, with 32–34 usable bright reference stars. The earlier estimate first removed a per-frame reference median, then calculated the median for each visit. Both use leave-one-out corrections. For the target, measured changes are in 100 × negative log flux units. TESS shows percentage-point changes in fractional depth, equal to first order.

| Calibration | Texas g′ | Texas r′ | Tenerife g′ | Tenerife r′ |
|---|---:|---:|---:|---:|
| TESS PDCSAP | +0.459 | +0.428 | −0.438 | −0.337 |
| Old 7 px | +0.113 | +0.221 | −0.413 | −0.700 |
| New 7 px | −0.395 | −0.409 | −0.040 | −0.213 |
| Old 10 px | +0.605 | +0.424 | −0.332 | −0.542 |
| New 10 px | +0.626 | −0.022 | −0.492 | −0.261 |

The target has the smallest joint RMS under the old calibration (0.215 percentage points), but six controls have smaller RMS under the new one (target 0.480), including two strict. No revised approach preserves the eight signs in selection.csv. This includes color and spatial corrections, odd/even splits, all frames and stability selection. The post-look factorial check in factor.csv keeps the exact old roster and only reverses the median order, flipping Texas r′ at 7 pixels. Expanded references with frame-first subtraction also lose the match. The alternate frame-first calculation uses all new off nights to center those references. Keep its centering change in mind. Drawing 4,096 different 15-star subsets from the eligible bright references gave all signs in 82 draws frame-first and 11 visit-first. Those are sensitivities to comparison choice. A deletion-only fixed reference list gives 10/341 matches instead of nine. The full re-ranking above is the direct comparison.

## Time controls

288 LCO exposures in 18 camera nights including two event sequences. 208 additional full CCD images were downloaded and 80 read from the earlier cache. Twenty with invalid celestial solutions were skipped. The primary analysis has nine usable Texas and four Tenerife off nights, permitting 36 synthetic pairs. Only Sep 2 has both telescopes on one control UTC date. It fails the sign pattern. The dates span Aug 19–Sep 18. Cross-date pairings test instrumental variation but share nights.

* Exact old reference lists and offsets with at least nine active references per frame give eight Texas and four Tenerife control nights (oldanchors.csv). Four of 32 pairs match the signs. Ten have a projection at least as high as the target, yet none is closer by joint RMS. Adding the measured TESS template in negative-log residual space yields just 6/32 sign hits. These controls include dates used to train the original roster.
* The new method reproduces all signs on four of 36 pairs. Checks with color or position trend give 3/36. The cross-fitted stability selection in anchor.csv retrains excluding the tested date, discards unavailable rows when checking reference coverage and verifies at least 15 eligible stars before choosing 15. A trial with incomplete downloads exposed this missing-data issue and was discarded.
* control.py splits UTC dates across train/test keeping common dates together. It resamples a whole star's two-site trajectory 8,192 times per method/group and reverses both colors and apertures together within a site. Null, injected, reversed and wrong-sign cases are in trials.csv. Only ten training and eight test target pairs underlie the primary resamples. The 99th percentile projection threshold recovers zero target injections and 7% on broadly matched stars with a similar false-trigger rate. The 90% recovery and 1% false-alarm requirements fail. These are conditional residual injections, without re-extracting pixels, and no amount of re-sampling supplies new nights.

## Spacecraft and crowding checks

The [MIT Sector 15 list](https://tess.mit.edu/wp-content/uploads/all_targets_S015_v1.csv) identified 25 other targets within 1° on camera 2 CCD 3. Use the same spacecraft cadence numbers, quality zero, separate ±0.6–1.6 d baseline fits and local medians within ±0.012 d. Subtracting the other stars' median changes leaves +0.486, +0.477, −0.468, −0.372 percentage points in PDCSAP. SAP and PDCSAP preserve the signs even when shifted by ±5, ±15 and ±30 minutes. At zero shift 1/25 PDCSAP and 4/25 SAP controls have all four signs. Two controls reach the target projection in either series. Of 82 other valid target phases on a 0.125 d grid outside ±2.2 d, 14 have the four signs in PDCSAP. None reaches the event projection. Phases overlap, the event was selected from TESS, and the two pipelines use the same data. This checks consistency with a local common mode, without providing independent confirmation.

[Target pixels](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0015/0000/0001/8533/6364/tess2019226182529-s0015-0000000185336364-0151-s_tp.fits) reproduce the standard 7-pixel SAP sum. CROWDSAP is 0.920. A linear time and pointing model trained on the wings gives a central SAP depth of 1.009%. The difference image and baseline centroids differ by 0.009 pixel in this aperture. Alternate masks give offsets around 0.10–0.15 pixel. No validated PSF localization follows.

The [known nearby M dwarf](https://doi.org/10.3847/1538-4357/abdd33) is Gaia DR3 2081900944807842560 at 1.95″, with roughly 0.46% of the primary's G light. Its BP−RP is missing here. That number is not a TESS-band flux limit. The paper considers this alternative in §5.3.1. If the companion produced the full TESS-sized change in each ground band, a simple centroid model predicts shifts of 6.6–8.9 milliarcseconds along the pair. Ground centroids with linear and quadratic plates plus color and three centroid definitions recover fewer than 38% of the injected offsets on matched controls. Their scatter easily accommodates zero and a unit blend response. No source assignment is justified. The decisive measurement would be resolved, repeated multicolor imaging through a predicted event, with stable baseline nights, in both components separately.

## Reproduction

From the private study directory use Python 3.13, requirements.txt and `sh replay.sh`. The compact archive includes derived observations and earlier frozen calibration data. For full extraction use `sh replay.sh /absolute/path/to/work/lifecrowd/data /absolute/path/to/work/lifenext/data`. The latter is read only. The original compact dependencies ccd.npz, field.csv, original.csv (meta.csv), pixel_changes.csv and oldjoint.csv (joint.csv) come from lifenext eb2638a. Files and product checksums are in files.json, tessfiles.json, tpf.npz and SHA256SUMS. Exact numerical hashes assume the reference environment.

Source discovery is documented in discover.py, coords.py and sequence.py. A MAST TAP cone timed out. The MIT list and [NASA-hosted archive](https://archive.stsci.edu/missions-and-data/tess) furnished all 26 light curves. Gaia DR3 comes from [ESA TAP](https://gea.esac.esa.int/tap-server/tap). [LCO archive](https://archive-api.lco.global/frames/) public identifiers, original sequence and cache selection are retained. Fresh retrieval with the sibling lifenext study available uses discover.field(), discover.tpf(), coords.py, getstars.py, sequence.py and fetch.py, with an empty sibling data directory created beforehand. Use a separate copy for live retrieval. Public metadata and catalog ordering can change. Raw images, temporary download URLs and external-cache files are excluded from the Git archive.
