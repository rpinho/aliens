# Why Kepler missed the fifth proposed repeat of Tabby's Star

**The lost interval coincides with a documented solar particle event.** Every one of 139 control stars carries exactly the same three manual-exclusion blocks as the target. Even though extra detector counts can be read, the tests below cannot establish or exclude a 1.1% repeat. The fifth period remains unresolved.

This is a private, retrospective follow-up to lifeperiod. The target SAP flags were previously known. Local locks precede each measurement stage in PLAN.md, SELECTION.md, MATCH.md, PIXEL.md and CALIBRATION.md. New comparison choices used metadata and file availability only. The direct-pixel extension was motivated by finding finite pixel measurements beyond the published SAP series. No external registration.

## Independent cause check

[Madurga-Favieres et al. 2026](https://doi.org/10.1093/mnras/stag1273) Table 1 suggests W5 at P=1367.3–1368.3 d. With Table 4 epoch BJD TDB 2458730.164 and nominal P=1367.8, the historical prediction is t0−2P = BJD 2455994.564 (BKJD 1161.564). A 21-hour event centered there intersects Q12 long-cadence numbers 51493–51536. The future nominal midpoint at t0+2P would be near March 1 2027 06:23 UTC. There is no assurance an event occurs.

[Kepler Release 17 Notes, Table 2](https://archive.stsci.edu/kepler/release_notes/release_notes17/DataRelease_17_2012082405.pdf#page=14) gives three long-cadence intervals affected by coronal mass ejections. [Kepler Data Characteristics Handbook §5.14.1](https://archive.stsci.edu/kepler/manuals/Data_Characteristics.pdf#page=39) warns against using these data because elevated particle flux affects dark current, cosmic-ray corrections and pointing. [Archive manual Table 2-3](https://archive.stsci.edu/kepler/manuals/archive_manual.pdf#page=19) identifies bit value 256 as manual exclusion.

| Q12 cadence numbers inclusive | Cadences | Target finite SAP | Target finite PDCSAP |
|---|---:|---:|---:|
| 49319–49423 | 105 | 104 | 0 |
| 49544–49589 | 46 | 46 | 0 |
| **51465–51685** | **221** | **190** | **0** |
| W5 midpoint interval, subset of third block | 44 | 20 | 0 |

We selected 160 other KIC targets of Kepler magnitude 10–13 from [NASA's Kepler stellar tables](https://exoplanetarchive.ipac.caltech.edu/) using distance in the inner field and position angle in an outer annulus. 21 Q12 file paths returned 404. Of 139 available controls, 104 were on channel 56 like the target and 35 on 53/55. They share the same module. These are independent stars, with shared spacecraft and detector systematics. All 140 time series have 4,044 synchronized cadence numbers. Manual flags match the documented intervals exactly across every star. There are no PDC observations in these blocks.

Each channel 56 star retains 20 SAP samples through the nominal event. Target SAP has five before center and 15 after, with a long missing stretch near center. Cosmic-ray aperture flags occur on 41% of target event cadences vs 2.5% in the 442 neighboring cadences. Median SAP background is 17,017 vs 9,404 electrons/s. The large or missing reported pointing corrections are invalid for fine astrometry. Placeholder values do not measure real excursions of hundreds of pixels.

## Could the extra measurements recover a transit?

We compared original SAP with direct pixel sums for the target and 48 same-channel stars selected by magnitude. Pixel flags and light-curve flags agree. Nominal optimal-aperture calibrated sums exist at 34/44 cadences for all 49 stars. The target's 20 coincident sums agree with SAP within a relative error of 7×10⁻⁸. Fourteen extra sums exist on compromised exposures. The raw target counts are present throughout. This does not validate the extra measurements.

A 21-hour trapezoid with 0.18 d ingress uses linear flanks at 0.55–1.55 d, at least eight samples per flank, 16 across the event and four per half. With manual exclusions respected, **zero of 201 tested periods** meet these conditions. The edge can have clean cadences while lacking two-sided support. Zero supported dates does not mean zero exposures throughout the range.

Exploratory recovery.py tests the compromised data on the actual sampling. Each comparison is assigned to one of three disjoint roles. A fixed subgroup supplies the additive median common mode, even KIC training stars set the amplitude threshold at the greater of 0.55% and their 99th percentile, and odd KIC stars test the result. Both half-depths must be positive and the smaller at least half the larger. For the pixel study each subgroup has 16 controls. The Table below uses direct counts from central.csv at the nominal W5 prediction with median subtraction.

| Exploratory estimator | 1.1% injected hits | Uninjected false triggers |
|---|---:|---:|
| Published SAP including flags | 7/31 | 1/31 |
| Optimal aperture, calibrated pixels | 9/16 | 0/16 |
| Optimal aperture, raw minus local background | 14/16 | 1/16 |
| Central 1.7 pixels, calibrated | 13/16 | 1/16 |
| Central 1.7 pixels, raw minus local background | 15/16 | 1/16 |

The empirical ≥90% recovery and ≤1% false-trigger rule fails jointly for every method at the nominal center. Even zero in 16 cannot validate 1% reliability. The apparent brightening of 2.24% in the target's direct calibrated aperture is reduced to an apparent 0.013% dimming after median subtraction. No estimator triggers a target transit across the scanned periods. That absence is inconclusive.

The 8,192 randomized draws per configuration preserve the whole trajectory at a star and a trial period, including timing gaps. They resample the same stars and increasingly overlapping events and cannot increase effective sample size. Across W5 the median-corrected raw core recovers 88.8% with 2.1% false triggers. Published SAP, if manual flags were disregarded, would recover 91.6% conditional on successful time support but only 80.9% overall. The calibrated aperture recovers 71.3%. Outside the three blocks, ordinary-period controls give conditional recovery around 92–96% for several methods. Wrong-sign, half-depth, partial-event and shifted controls are retained in recovery.csv. The shifted comparison is an alternative signal evaluated at the fixed trial time, without changing the fitted baseline.

Raw-count methods subtract the median of all collected non-aperture pixels for common processing in ppack.py. The preliminary target-only check in common.py instead uses pixels beyond a four-pixel radius. Sky, detector pedestal, flux leakage, source blending, cosmic rays and true stellar variability all limit interpretation. Synthetic changes scale the estimated stellar component rather than dimming the pedestal. The injections do not replay the spacecraft pipeline or model source-dependent correction failures. An independent midpoint statistic in second.py tests simple medians against unaffected ±8 d controls. At W5 it falsely triggers in 3/48 raw-core controls and 8/104 published-SAP controls. second.py also verifies fitted amplitudes and injections against direct least-squares solutions.

## Reproduction

From this private archive with Python 3.13 and requirements.txt, run `sh replay.sh` for compact replay. For full original reconstruction run `sh replay.sh /absolute/path/to/work/lifeexclude/data /absolute/path/to/work/lifeperiod/data`. The two caches contain the selected Kepler files, with the original target Q12 light curve reused read-only. SHA256SUMS includes compact arrays and derived tables. Files, URLs and download hashes are in files.json, target.json and pfiles.json. The closest-star input is starlist.csv. For new retrieval in a separate copy use source.targets(), query.kic(), query.pixel(), fetch.py and pget.py in this order with a sibling data directory prepared. Early MAST and VizieR cone attempts are unused. The KIC table and availability may change. No external publication.
