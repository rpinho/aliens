# KIC 8462852. Five candidate windows and a timing inconsistency

**Conditional on the paper's fourth period, center the search at Jan 15, 2027, 23:05 UTC.** A 21-hour transit could extend from roughly Jan 15 12:06 through Jan 16 10:03. This is a conservative contact envelope obtained by taking the displayed epoch and period ranges as bounds. It has no formal coverage probability. No repeat or artificial origin is established.

The five published windows cannot be reconstructed from Kepler/TESS gap geometry alone. There are extra windows even with no masking. The fourth published window has observations of a much shallower dip, and the fifth midpoint has only manually excluded raw measurements. Other surveys, RV models, and dynamical assumptions matter. This private audit does not challenge the authors' full posterior with an alternative posterior.

## Timing audit

[Madurga-Favieres et al. 2026](https://doi.org/10.1093/mnras/stag1273), [preprint](https://arxiv.org/abs/2607.20643), abstract, Tables 1 and 4 and §§3.3, 5.3.1. The PDF page 5 table image was checked independently of its text extraction. Local reference `../../lifenext/paper.pdf` SHA256 bc4a0e637a54a5a1b96905a17dacfb196e17131b843b80f28f79eb9134b7e10f. The companion's reported RV mass constraint is tentative. The dates below follow the printed **period** ranges rather than inferring the authors' intentions from the conflicting date columns.

| Window | Period (days) | Nominal center range, UTC | First to last possible contact with ±0.004 d epoch buffer |
|---|---:|---|---|
| 4 | 1345.648 ±0.008 | Jan 15 22:42–23:28, 2027 | Jan 15 12:06–Jan 16 10:03 |
| 5 | 1367.3–1368.3 | Feb 28 06:23–Mar 2 06:23, 2027 | Feb 27 19:47–Mar 2 16:58 |

In epoch.csv the arithmetic is BJD TDB 2458730.164 + 2P. For window 4 it gives 2461421.460 at the nominal center (Jan 15 23:04:36 UTC geocentric). The ±0.008 d contributes ±23.04 minutes after two cycles. The epoch contributes ±5.76 minutes separately. Taking both extremes would span 57.6 minutes in center time. Table 1 gives a 23-minute gap, the two printed UTC times span 24 h 28 m 48 s and the two printed BJD values span 48 h. The BJD start corresponds to Jan 14, one civil date earlier than the printed UTC start. Window 2's period edges imply May 3–5 2025, while its UTC row ends on May 7. A start-to-end transit duration and a range of midpoints answer different questions. These discrepancies cannot all be explained by that distinction.

epoch.py iteratively removes barycentric delay at the geocenter using Astropy and cross-checks a direct ERFA Earth vector projection, standalone leap-second table and Unix conversion to 0.08 s. Both use related ephemeris routines. UTC uses known leap seconds and assumes no future change. The quoted precision is arithmetic, not an observational timing guarantee. Neither the epoch/period covariance, period truncation, duration uncertainty nor transit timing variations have been propagated probabilistically.

## What the archive actually constrains

NASA [Kepler archive](https://archive.stsci.edu/kepler/) Q0–17 for KIC 8462852, TESS TIC 185336364 two-minute S14,15,41,54,55 and [TESSCut](https://mast.stsci.edu/tesscut/) 5×5 images from S75,81,82. S75 supplements the paper's sectors. The latter three use a finite 3×3 flux sum as a **coverage proxy** in both flux columns, never as calibrated PDCSAP. S75 cannot cover the published periods. exposures.csv uses days relative to t0. Of 66,864 finite Kepler timestamps 65,916 have positive SAP, 65,268 positive PDCSAP and 56,346 pass both plus zero quality. The 125,595 finite TESS timestamps use the same barycentric scale after applying different reference epochs.

For cadence center t relative to t0 and duration D, forbid any period with |t−nP| < (D + cadence spacing)/2 for a nonzero signed integer n. Counting full nominal cadence widths overstates true integration slightly and favors coverage. Take the continuous complement, without a period grid, and compare it with a 0.001 d grid and independent signed nearest-sample checks across the full 776–2000 d prior. We also test point samples. Geometric non-overlap is sufficient to hide a repeat, but one overlapping flagged observation can never by itself establish an exclusion.

| Coverage policy | Free intervals, 18 h | 21 h | 24 h |
|---|---:|---:|---:|
| Any finite timestamp, even missing flux | 15 | 12 | 9 |
| Any finite positive SAP | 16 | 13 | 9 |
| Finite positive PDCSAP | 20 | 18 | 11 |
| Both and zero quality | 23 | 22 | 14 |

Counts apply to 1,000–1,400 d. For the full published prior the SAP count at 21 h is 38, including periods too long to have a repeat in either mission. Files intervals.csv, stats.csv, independent.csv, fraction.csv, flags.csv and maskbound.csv retain all variants. Mask q001 removes Kepler PDC samples more than 0.1% below a quarterly median. m001, h001 and m010 use a five-day moving median, 80th percentile, or one-percent dip depth. The paper's exact event-level mask and all RV/ground cuts are unavailable here. These masks illustrate sensitivity. They do not reproduce its algorithm.

* W1 and W3 midpoints have no contemporaneous Kepler flux. W2 falls within a deep irregular dip. All 43 positive PDC measurements at its midpoint are removed by q001. The local left/right fitted depths there are 3.3% and 10.6%, incompatible with the simple template.
* W4 maps to Kepler BJD 2456038.868, with 42 SAP, 41 PDC and 35 strict points in the nominal event. The maximum drop vs Q13 median is 0.367%, consistent with the paper's discussion. Flanking linear baselines instead give fitted 0.224–0.261% for the 21 h template across settings. Best offsets in timing.csv span −0.006 to +0.009 d. This event was already known. The q001 gap is 19.13 h wide and centered at period 1345.648149 d. It contains an 18-hour model, but a 21-hour model at W4 retains four to five cadences over its period range. A different baseline changes those counts.
* W5 at 1367.8 d has 20 positive SAP points, all carrying [manual exclusion bit 256](https://archive.stsci.edu/kepler/manuals/archive_manual.pdf#page=19), and no PDC. At 1368.3 d there are 19 strict points. Their presence alone cannot exclude the edge.

## Counterexamples and follow-up

The labels G01–G13 in opportunities.csv index **geometry only**. LCO metadata from [the public archive](https://archive-api.lco.global/frames/) for 2014–Dec 11 2026 cover relevant repeat opportunities in those intervals and W4/W5. We checked level 91 exposures whose footprint contains the star. The 114 successful subqueries yield 2,493 unique exposures. ground.csv records 42 campaign ranges. The nominal 21-hour overlap fractions in uncovered.csv are geometric and use approximate geocentric timing. No ground flux or other archives were used to veto a period.

* G08 is a concrete gap in Kepler Q14 at P=1295.725963–1295.860620 d. Even the center of the surviving 24 h range with epoch allowance has no data nearest the predicted 2012 July 30 event for 13.73 h on either side. No matching LCO exposure in the 2016, 2023 or 2026 windows was found. Its 2026 Oct 8 center interval was 02:43–09:11 UTC. Check independent ground archives for these dates.
* G12, P≈1371.35917 d, has a possible March 8 2027 08:56–09:30 UTC center range. It fails the 24 h test. G13, P=1399.101378–1399.195130 d, has possible centers May 2 20:48–May 3 01:18 UTC. P=1399.134628–1399.161880 d survives the 24 h test with ±0.004 d epoch buffer. Neither has an overlapping LCO frame in the checked prior windows. These are **additional search intervals, with no detected signal**. W5 has 38 historical LCO exposures potentially overlapping parts of its range and 35.7% of the period span untouched by any of them.
* Using 43 Table B1 measurements in 29 inverse-variance daily bins, a simple fixed-conjunction circular RV sensitivity fit with a constant offset, nonnegative K and added 215 m/s jitter gives χ² of 26.26 at G08 vs 26.42 at W3 and 30.40 at G13. Absolute improvements over constant velocity are small, and these selected comparisons are not significances. velocities.csv and orbit.csv vary binning, jitter, offset structure and eccentricity. LOO values hold the selected angle fixed while dropping one night. They neither reconstruct nor outweigh a joint fit.

## Calibration and failure cases

empirical.py samples 16,384 random Kepler centers, requires seven samples on each event half and ten on either flank, then fits a cadence-integrated 21 h trapezoid with 0.18 d ingress. It calibrates the larger of 0.5% and the empirical 99.5th percentile of the depth on even quarters, and tests odd quarters with both halves positive and within a factor of two. Injection is multiplicative on observed flux, with fixed unaffected baseline windows. Coverage is conditional, and overlapping draws are dependent.

PDCSAP and SAP recovered respectively 99.1% and 99.0% of 1.1% events on 7,393 and 7,414 supported test centers. The strict data recovered only 3.3% of 7,054 because its training threshold was 1.137%. Null, brightening and half-event controls produced zero triggers in these draws. Shorter grid-spaced controls and different training splits in partition.csv bring strict recovery back above 98%, showing instability. No claim of a calibrated exclusion. A 0.1% downward cut using the flanking baseline after injection drops the entire half-depth core in 99.5% of 1.1% PDC injections. A transit can thus create its own mask. This is a censoring demonstration, not a claim that the authors used that cut to search for transits.

## Reproduce

Run `sh replay.sh` from this directory using Python 3.13 and requirements.txt. Run `sh replay.sh /absolute/path/to/work/lifeperiod/data` to re-extract the original files. Download manifests are files.json, cuts.json and s3.json. For a live retrieval in a separate copy use observe.py, get.py, probe.py and visits.py with ../data present. Cutout archives can vary byte-for-byte on regeneration. rvparse.py can rebuild B1.csv from the original, hash-checked paper and text in work/lifenext. The compact replay uses the frozen table. The source directory stays private. Historical leap-second conversion and inclusion of the Jan 2014 rotation are regression-tested. PLAN was locked before new observations, CALIBRATION before matched filtering after seeing cadence counts, and GROUND and RV registered after the initial geometric result. The paper and prior W4 dip were known. No external registration.
