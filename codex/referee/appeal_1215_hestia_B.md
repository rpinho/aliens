# Referee report, batch B (13 studies)

Blind referee, 2026-12-15. All reruns used `<local>` (Python 3.12), one at a time, on copies in `_scratch_B/<study>/`. No study folder was modified and nothing was downloaded. Where a script needed a file that was excluded from staging, I either ran only the stages that did not need it, or used a small driver in `_scratch_B/*.py` that replaced the extraction step (`cut`/`measure`) with a no-op so the existing CSV inputs were used. Each case is stated below. In `_scratch_B/lifehresolve` I replaced `fetch.py` with a two-line stub, because the original reads the excluded `queries/field` at import. In `_scratch_B/lifehwing` I added `larger.csv` copied from `../lifehstd` (identical SHA256 to the hash recorded in the staging log).

All 13 studies concern Hestia-2 (Gaia DR3 5628404318169472 / J025411.56+055258.2). None presents an unexplained feature as evidence of alien life. Every README explicitly says there is no evidence of technology.

## Summary table

| Study | Question | Headline claim | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| lifehposition | Could a fixed-sky (stationary) background source supply the variable W2/W1 light? | No detected displacement. A stationary source near the star's mid-2019 position cannot be excluded; ≥85% sensitivity is reached only at ≥0.80″ (W2) / ≥1.00″ (W1) from that point | PASS-WITH-NOTES | Full replay (run, score, injection, validate, alternate, offset ×2 bands, independent, pair) from staged cutout npz: **every CSV byte-identical**; the regenerated excluded CSVs match their staged hashes | The primary signed-motion gate failed and was replaced by an offset test before the target was examined (documented). The 0.80″ "≥85%" is 44/49 (95% binomial 78–97%). The moment estimator failed one split |
| lifehrecur | Does the summer-2025/2026 D4 (≈W1) brightness ratio recur in held-out SPHEREx frames? | D4 ratio 1.051–1.062 on all accepted paths; D5 unopened (gate failed); D2 trigger not robust | PASS-WITH-NOTES | check.py; gate + decision stage via driver from field.csv/object.csv: gate.csv, decisions.csv, coverage.csv, winter.csv, repeat.csv all hash-match | The frames are from the same visits as the earlier analysis, so this is not an independent epoch (README says so). fixed.py (static-template stress) needs the excluded ckp00_4500.fits; compare.py needs the excluded first_field.csv; stamp extraction needs the excluded field.npz |
| lifehrep | Do two skipped D3 frames near the leverage point preserve the D6/D3 tension with a slow-dust model? | Both new frames together give L-bounds 0.34–0.72 > 0.25 under all four tolerance and extraction settings; the original frame alone was method-dependent | PASS-WITH-NOTES | Local gate (control.csv, gate.txt=False) and target contrast (contrast.csv) recomputed via driver from controls.csv/candidate.csv: identical | LP bounds (models.csv, single.csv) cannot be rerun because pass/*.xml filter curves were excluded; I checked them against the README only. The revised gate was frozen after the first gate failed (documented). The cap L=0.25 has no physical basis (README says so) |
| lifehresolve | Do 1999/2000 2MASS Ks images show a centroid shift toward the hypothesized fixed location? | Measured shift +0.062″/−0.001″ vs a 0.12×sep trigger; 30% injections recovered 302/308 and 66/68 with 5/308 and 0/68 false triggers | PASS-WITH-NOTES | run.py, run.py --local, target.py, window.py, check.py (catalog-WCS loop skipped): all outputs hash-match, including the regenerated excluded localcontrols.csv | The constraint is at 2.16 μm in 1999–2000, not at W2 in 2014–24 (stated). "Independent" images share pipeline and optical reference (stated). The fixed location (0.4696″, from lifehlow) is not the same as lifehposition's R_eff (0.371″) |
| lifehrot | Does Hestia-2 keep Gaia DR4's 23.60 d rotation signal in post-Gaia ground photometry? | No: ASAS-SN g 0.81 mmag, ZTF g 3.19 mmag vs Gaia 20.61 mmag; a 2026-only 31.8 mmag hint is fragile | PASS-WITH-NOTES | design, analyze, tess, year, robust, fresh, transit, thermal + inline replay assertions: all hash-match | field.py (comparison-star subtraction, the 31.43 vs 1.49 mmag result) cannot run because inputs/field/*.csv were excluded; if run it crashes and leaves an empty comparisons.csv. The exclusion is for a coherent sinusoid in g/r, not in Gaia G |
| lifehseason | Does the red D6/D3 colour persist in summer 2025 and 2026, and does a ZTF i point challenge a slow dust model? | D6/D3 relative to field 2.81/2.87 (2025) and 2.96/2.92 (2026); at ×1.25 no slow solution reaches observed i=13.083 | PASS-WITH-NOTES | IR gate (ircheck.csv) and signal.csv recomputed via driver from controls.csv/candidate.csv: identical | LP, projection and verify stages cannot be rerun (pass/*.xml excluded). The README table quotes projection.csv (242/250/266/277 shapes), whereas models.csv/analytic.csv count 250/254/277/279 shapes on a different pre-filter. "1.64×" is 1.649 (rounds to 1.65). The speed cap is illustrative |
| lifehstd | Would a uniform D3/D6 calibration error of the needed size show up in neighbouring stars? | 47 matched stars give multipliers 1.00–1.04 (99% upper ≤1.060, ×1.05 ≤1.113), below the required 1.131 (aperture) / 1.174 (profile) | PASS-WITH-NOTES | Gate stage (summary.csv, stress.csv) recomputed from stars.csv: identical to 5e-9 | The photometric transfer (stars.csv itself) needs the excluded raw/ (CK spectra, Vega, SVO, catalogs). Adversarial template choice makes aperture overlap the requirement (1.1355 > 1.1307), which the README states |
| lifehvisir | Inventory and integrity check of the ESO VISIR B10.7 data for the target | 56 science + 6 standard files verified; no flux or detection claim | PASS-WITH-NOTES | No script can run (all read ../raw FITS). Metadata recounted from CSVs: 56 files / 331,070,609 B, 6 / 35,733,312 B, 138 night rows, ABBA×14, 04:27:07–05:24:55, airmass 1.162–1.213, standard airmasses, throws, cycles, EXPTIMEs: all match | The checksum and bit-flip claims cannot be checked here. replay.sh relies on `git diff`, so it cannot run in the staged copy |
| lifehwing | Does the suggested summer-2025 W2 deficit repeat in held-out D5 frames? | No 6% deficit (the 4% test failed its gate). All four main ratios are opposite in sign, 1.031–1.045 | PASS-WITH-NOTES | Full replay (synthetic, judge, target, check) incl. regeneration of excluded field.csv: **all SHA256SUMS OK** | The opposite-sign ratios are not unusual: 209–222 of 245 controls fall below them, so the target is around the 85–91st percentile (not stated in the README). No test of an increase was preregistered (stated) |
| lifehwise | Can one fixed star + steady cool + variable warm blackbody fit 26 years of photometry? | Yes: 62 (Tw,Tc) pairs at strict tolerances (960–1030 K / 190–280 K); warm+cold = 14.1% of stellar power now | PASS-WITH-NOTES | No script can run (all import template.py, which needs the excluded vega.fits, ckp00_4500.fits, pass/*.xml). Every README number checked against solutions/limits/ranges/energy/residuals/area CSVs: all match | The existence claim rests on verify.py/fixedcheck.py, which cannot be rerun here. The word "conventional" in the title goes beyond the text: the model needs ~14% of stellar luminosity reprocessed and has no established physical origin |
| lifeviscal | Can a same-night VISIR B10.7 flux calibration be established from standards? | 0.17917 mJy/ADU for the stated estimator; no astrometric validation | PASS-WITH-NOTES | Conversion table recomputed from beams.csv + zerop_cohen_Jy.txt (all radii, mean/alt sky): identical. controls.csv summaries match README | reduce/transfer/controls/tests need raw FITS (and the excluded .tfits). The factor comes from 4–12 Jy standards and would be applied to a ~17 mJy source; linearity is untested (stated). There is no airmass/extinction correction |
| lifevisfield | Is there a repeatable four-beam signal in the VISIR science field? | One compact ~17 mJy signal at (410,305) repeats in discovery and held-out halves; no other peak replicates | PASS-WITH-NOTES | completeness.py rerun from m/q caches: completeness.csv/.txt byte-identical; held-out family counts [1,107,119,68] and grouped ranks 1/4…1/128 recomputed from events.csv/m.cache | detect/verify/morphology/stress need raw FITS or the excluded f.cache.npy. This is a pointed observation of the target, so finding one source near the pointing is expected; the README correctly makes no identification. Per-event matched flux trends with time (ρ=0.73, verify.txt), which the README notes only as the half split |
| lifevispoint | Can ESO metadata tie VISIR detector pixels to absolute sky positions? | No: no acquisition image; guide-corrected hold-out misses all >0.5″ (RMS 0.966″) | PASS-WITH-NOTES | Hold-out arithmetic recomputed from beams.csv + offsets in result.txt: all RMS/miss values reproduce to 1e-4; the guide-permutation ranking reproduces | The archive-query and Gaia-match parts need the excluded raw/ (TAP JSON, headers) and cannot be checked here. This is a negative (null) result, so the risk of overclaiming is low |

## FATAL items

None. No study has a headline that fails to follow from its code and results, no rerun number differed, and no study presents an unexplained feature as evidence of alien life or technology.

These are not fatal, but readers should know them:
1. Four studies (lifehvisir, lifewise, lifevispoint, and the photometric stage of lifehstd) cannot be rerun from what was staged at all. Only consistency between their README and result files was checked.
2. Several replay.sh scripts cannot run as written in the staged copies. Their SHA256SUMS lists include excluded files, or they rely on `git diff` or a `../env` interpreter. lifehrot's field.py truncates comparisons.csv to 0 bytes before it crashes when its inputs are missing.

## Detailed notes per study

### lifehposition — PASS-WITH-NOTES
- **Question:** could a variable source fixed on the sky (supplying the flux above the faintest visit) produce the NEOWISE light curve while leaving the measured photocentre consistent with Gaia motion?
- **Rerun:** `run.py` (reduce from staged `field*.npz`) reproduced 97 W2 / 249 W1 controls. The regenerated `field1.csv`, `field2.csv` and `adjusted_field2.csv` match the SHA256 values in `_STAGING.txt`. `score`, `injection`, `validate`, `alternate`, `offset` (both bands), `independent` and `pair` all produced byte-identical CSVs. Each took under 3 s.
- **README numbers verified against the reruns:**
  - W2 displacement 0.135″/0.147″, exceeded by 58 and 56 of 97 controls, and by 17 and 18 of 40 bright controls.
  - W1 0.045″/0.074″, exceeded by 240 and 230 of 249.
  - The 0–1.5″ trigger table: 1, 11, 33, 44, 48, 49 of 49.
  - Fourier 43/49 and 46/49 at 0.70″/0.80″; 48/49 for the 2010 fixed-position case and 38/49 for 2026.
  - Ideal vs real evasive recovery 44/48 → 36/48.
  - Signed false alarms 10/97 and 40/249.
  - Pair 45/82 and 42/82.
- **Caveats for readers:**
  - (a) The preregistered primary test (signed motion coefficient) failed calibration. The study then switched to a 2-D offset test before opening the target. The switch is documented in OFFSET.md/SENS.md, but it is still a revised analysis.
  - (b) "≥85% recovery at 0.80″" rests on 44/49 (95% CI 78–97%). It is a sampled sensitivity, not an exclusion boundary.
  - (c) The moment estimator failed one of two splits (3/49).
  - (d) The phase-split localization varies from 0.111″ to 0.366″, so the fit gives no precise position.
  - (e) Inputs are private reductions of FITS frames whose hashes are listed in images*.json. The rerun starts from the extracted cutouts.

### lifehrecur — PASS-WITH-NOTES
- **Question:** in 120 SPHEREx frames disjoint from earlier work, does D4 (≈W1) show summer 2025 brighter than summer 2026 by >4% after field calibration?
- **Rerun:** `check.py` reproduced repeat.csv. A driver (`_scratch_B/recur_drv.py`) ran `prepare` and `trial` with the extraction step disabled. It regenerated gate.csv, decisions.csv, coverage.csv and winter.csv, all hash-identical. Band 4 decisions range 1.0534–1.0618 aperture and 1.0511–1.0614 PSF, all crossing 1.04.
- **README numbers verified:**
  - 76 matched stars, none with a raw ratio as large as the target's (n_over=0).
  - 99% intervals 1.0506–1.0614 / 1.0488–1.0642.
  - D5 gate 4–7 false triggers, 54–59 recoveries (fail).
  - D2 only the quad paths pass (3/66).
  - leave.csv: 112 trials, 64 eligible, minimum ≥1.044.
  - static.csv range 0.9974–1.0077.
- **Not rerunnable:** fixed.py (excluded ckp00_4500.fits), compare.py (excluded first_field.csv), and stamp extraction (excluded field.npz).
- **Caveats:**
  - The held-out frames come from the same visits, minutes apart, and share calibration. This is a repeat across readouts, not a new epoch, and the README is clear about that.
  - The title "looks dimmer near 3.4 μm" refers to summer 2026 relative to summer 2025, a field-calibrated ~5–6% effect that could still be a colour-dependent calibration error.
  - The opposite-direction W2 claim is explicitly unverified.

### lifehrep — PASS-WITH-NOTES
- **Question:** do the two D3 frames skipped by the every-other-frame retrieval (±129 s around the leverage frame) keep the infrared–optical tension with a slowly varying dust model?
- **Rerun:** a driver (`_scratch_B/rep_drv.py`) ran `blind.calibrate()` and `inspect_target.main()` from controls.csv and candidate.csv with extraction disabled. control.csv (including the failed local gate: frame 4 aperture 1/22, 4.66%), gate.txt=False and contrast.csv (2.76/3.07, 2.87/2.88, 2.94/3.00 local; 3.04/3.27, 3.16/3.09 outer) reproduce exactly.
- **README tables match models.csv and single.csv:**
  - Original-only aperture 1.25: 0.535–0.567.
  - Both new: 0.606–0.638 aperture and 0.690–0.723 profile at 1.25; 0.343–0.375 and 0.455–0.487 at 1.30.
  - Frame-2 aperture at 1.30: 0.201–0.230, which permits L=0.25 as stated.
  - Minimum g 14.932/15.249/15.459 vs observed 14.350.
- **Not rerunnable:** the LP itself, replace.py and bridgecheck.py (pass/*.xml excluded); checked.py and localtest.py (FITS).
- **Caveats:**
  - The joint aperture+PSF gate on a far field was adopted after the local aperture gate failed (NEWFIELD.md). The target was not opened in between.
  - The "2× recovery" test multiplies held-out ratios, so it validates the classifier, not the absolute calibration (stated).
  - The local and outer normalisations differ by ~10%.
  - L=0.25 is illustrative.
  - All three D3 frames come from one 4-minute visit, so a shared D3/D6 calibration error cannot be excluded (stated).

### lifehresolve — PASS-WITH-NOTES
- **Question:** in 2MASS Ks (Dec 1999 north, Sep 2000 south), is the target's centroid shifted toward a hypothesized fixed source 0.4696″ ahead of the Gaia 2016 position?
- **Rerun:** run.py, run.py --local, target.py and window.py reproduced every output, including localcontrols.csv (excluded but regenerated with the matching hash). The stress part of check.py reproduced stress.csv; I skipped its catalog-WCS loop because queries/ was excluded.
- **README numbers verified:**
  - Signed shifts +0.0291 and −0.0006 of separation, i.e. +0.062″ and −0.001″.
  - Moments +0.057″ and +0.027″.
  - 30% gate: 302/308 and 66/68 recovered, 5/308 and 0/68 nulls.
  - 20%: 66.9% and 69.1%; 25%: 93.2% and 88.2%.
  - 50% invalid (8.1% losses).
  - Correlations |ρ| ≤ 0.175.
  - Swap recovery 97.8–98.5%; sign-flip 0.7–1.7%.
  - CPAPIR local false-trigger rates 14.0%, 18.0% and 5.31%.
  - JWST windows and flux floors (1.48 mJy, 0.22 mJy noise).
- **Caveats:**
  - This is a 2.16 μm, 1999–2000 constraint under a same-brightness assumption. It says nothing directly about the 2014–24 W2 excess (stated).
  - The two images share 2MASS processing and reference frame.
  - The hypothesized location comes from lifehlow and differs from lifehposition's R_eff.
  - Archive non-detections are search records, not proof of absence (stated).

### lifehrot — PASS-WITH-NOTES
- **Question:** is Gaia DR4's 23.60 d rotation modulation (20.61 mmag) present in post-Gaia ASAS-SN and ZTF?
- **Rerun:** design, analyze, tess, year, robust, fresh, transit and thermal all reproduce their hashes, and the replay.sh inline assertions pass.
- **Numbers verified:**
  - Amplitudes 0.81/3.19/2.31 mmag; tails 0.948/0.535/0.583.
  - Control recoveries 8192/7858/7768.
  - Robust injection floor ≥19.46 mmag; 2026 season 31.79 mmag at phase −0.274.
  - Slope-term peak moves to 66.18 d.
  - Forecast extrema; thermal 0.149 au, 483 K, 684 K, ratio 32.
- **Not rerunnable:** field.py's comparison-star step (inputs/field/*.csv excluded). The 31.43 vs 1.49 mmag and 12-star results are therefore unchecked. If field.py is run without those inputs, it truncates comparisons.csv before crashing.
- **Caveats:**
  - "Does not maintain" means that a coherent ~20 mmag sinusoid at that period, with any phase, is absent from the g and r windows. It is not a claim about Gaia's own data, or about a weaker or evolving signal. G and g amplitudes need not be equal.
  - The 2026 hint was selected post hoc and is fragile (stated).
  - The 2026 forecast is a falsifier, not a result.

### lifehseason — PASS-WITH-NOTES
- **Question:** does the very red D6/D3 colour persist in new summer frames, and does a near-simultaneous ZTF i point rule out slow models?
- **Rerun:** a driver (`_scratch_B/season_drv.py`) ran `blind.gate()` and `unmask.py` with extraction disabled. ircheck.csv (N=37/60, 0 false, 100% recovery) and signal.csv (2.81/2.87, 2.96/2.92) are identical.
- **README table matches projection.csv (mode = full):** 242/250/266/277 shapes, i bounds 13.5028/13.6253/13.0913/13.2072, ok10/ok25 0/0, 0/0, 10/43, 0/14. Further checks:
  - Dropping the new frames leaves the bounds unchanged; dropping the cluster admits 25 and 91.
  - The LP verdicts in models.csv agree.
  - measure.csv gives i=13.083 with shifts +0.029 and −0.005.
- **Not rerunnable:** season, solve, verify and projection (pass/*.xml excluded).
- **Caveats:**
  - The "feasible shapes" counts in the README come from the projection method. The LP table (models.csv) uses a different pre-filter with 250/254/277/279 shapes.
  - "1.64×" should read 1.65×.
  - The conclusion depends on the illustrative cap of 0.25 per day, on blackbody+Gordon shapes, and on one i point. The README states all three.

### lifehstd — PASS-WITH-NOTES
- **Question:** would the D3/D6 multiplier needed to reconcile the January exposures appear as a common offset in 213 field stars with 2MASS/AllWISE-predicted colours?
- **Rerun:** the `gates()` stage was re-executed from stars.csv. summary.csv and stress.csv agree to within 5e-9 (the residual is CSV rounding).
- **README numbers verified:**
  - 47-star CK 1.0435 (1.0170–1.0596) aperture and 1.0298 (1.0014–1.0426) profile; Planck and slope rows.
  - Local 22-star 1.0209/0.9982, upper 1.0922 → 1.1468.
  - exact.csv CKhi 1.08146 → 1.13553 (overlaps 1.13065).
  - Requirements from models.csv: 1.13065/1.17444, 1.14223/1.18700, and 1.03869/1.07839 at 1.30.
- **Not rerunnable:** run.py, measure() and verify.py (excluded raw/ spectra, responses and catalogs).
- **Caveats:**
  - The "required" multiplier inherits the arbitrary L=0.25 cap from lifehcal.
  - Under adversarial template choice, or at tolerance 1.30, the field stars no longer exclude the correction (stated).
  - Stars on the same images share calibration.
  - There is no test at the target's detector location (stated).

### lifehvisir — PASS-WITH-NOTES
- **Question:** inventory and integrity verification of the ESO VISIR B10.7 science and standard frames.
- **Rerun:** not possible, because every script reads ../raw FITS.
- **Checked from CSVs:**
  - File counts and byte totals; the ESO night query (138 rows); target list = query.
  - ABBA×14 ordering; start/end times; airmass 1.162–1.213 vs standards 1.002–1.084.
  - EXPTIME 56.9316 vs 75.9924 s; throws 8/13″; cycles 227/303.
  - Standard model fluxes and separations in models.csv.
- **Caveats:** the CHECKSUM/DATASUM, bit-flip and decompression-hash claims cannot be verified without the raw files. replay.sh relies on `git diff` and `../env`. The study makes no astrophysical claim.

### lifehwing — PASS-WITH-NOTES
- **Question:** is the summer-2025 W2 deficit suggested earlier present in held-out D5 (blue side of W2) frames?
- **Rerun:** full replay with `larger.csv` taken from lifehstd (same hash). Every SHA256SUMS entry passes, including the regenerated excluded field.csv.
- **Numbers verified:**
  - Gates: 2% trigger 16–19 false and 174–185 recovered (fail); 3% trigger 4–9 false and 203–211 recovered (pass).
  - Ratios: aperture 1.0307–1.0409, profile 1.0357–1.0452.
  - Seven east/west checks are also >1.
  - 56 leave-one-out cases with minimum 1.015, so no sign change.
  - Nearest-pair ratios 1.081–1.104.
  - Only 13 stars in the 3.98–4.25 μm subwindow.
- **Caveats:**
  - The `other` column shows that 209–222 of 245 controls have both ratios ≤ the target's. The target therefore sits around the 85–91st percentile, so the "opposite direction" result is ordinary scatter, not a detected increase. The README's statement that it "cannot prove a change of the opposite sign" is correct but understates this.
  - Only the blue end of W2 is covered (stated).

### lifehwise — PASS-WITH-NOTES
- **Question:** can a fixed 4500 K photosphere, a steady cool blackbody and a single warm blackbody with variable amplitude (or variable temperature) fit Ks, WISE, NEOWISE, SPHEREx and ZTF under stated tolerances?
- **Rerun:** not possible, because template.py loads the excluded vega.fits, ckp00_4500.fits and pass/*.xml at import.
- **Checked from result CSVs:**
  - 62 solutions at tol 0.05 (960–1030 K / 190–280 K), 461 at 0.10 (9 at 1150 K); ±0.05 W1 shifts give 850–930 / 1080–1140 K.
  - Over-last ≥1.385 (1.2839 at 0.10); over-peak 0.938.
  - Energy 11.47–16.74%; nominal 14.12% vs 6.20%.
  - Residual maxima per data set: Ks 0.005, unWISE 0.0445, NEOWISE 0.0418, cryo W1/W2 0.0306, W3 0.0435, W4 0.0627, ZTF 0.0894, AllWISE W1 0.0764.
  - ranges.csv envelopes 16.4–22.2 / 11.9–18.0 / 12.0–16.8 / 10.6–15.0 mJy.
  - Solver tests (8192/0/75 and 8192/0/0).
- **Caveats:**
  - The headline is an existence proof from a fitted family that cannot be rerun here.
  - "Conventional" in the title should be read as "simple thermal-component model". The model needs ~14% of stellar power in reprocessed emission, has no geometry or energy source, and the README itself says no physical origin is established.
  - The W1 calibration (±0.05 mag) moves the allowed temperatures substantially.

### lifeviscal — PASS-WITH-NOTES
- **Question:** what is a usable same-night VISIR B10.7 point-source flux scale, and do the standards constrain astrometry?
- **Rerun:** not possible for reduce, transfer, controls or tests (raw FITS needed). Recomputed from beams.csv and the ASCII Cohen catalog:
  - ADU/Jy for all apertures: 6142.4, 5555.3, 5648.9; bracket median 5581.3; range 5428–5849.
  - 0.17917 mJy/ADU, and 0.23741/0.19459/0.16169/0.15557 at the other radii.
  - Mean-sky 0.17997 and HCYCLE 0.17918.
  - controls.csv: blank SD 1.70–1.73 / 0.41–0.48; injection response 0.982–1.014 / 0.863–1.125; with a 3 px shift 0.739–0.965.
- **Caveats:**
  - There is no airmass or extinction term, and the science airmass is outside the standards' range.
  - The ~1000× flux extrapolation from Jy standards to mJy targets is untested for linearity.
  - The factor is estimator-specific (a 50% spread across apertures).
  - The two catalog formats are the same calibration (stated).
  - The astrometric limits are correctly stated.

### lifevisfield — PASS-WITH-NOTES
- **Question:** with a frozen odd/even split, is there a replicating four-beam point source in the VISIR science field?
- **Rerun:** completeness.py from the staged m/q caches reproduced completeness.csv byte-for-byte, along with the README recovery figures (10 mJy 99.6–100%, 9 mJy 79.9–100%, 3.5 mJy masked 97.9–100%, 3 mJy 89.0–98.8%, zero-flux 0/1 hits). From events.csv and m.cache I recomputed the held-out family counts [1,107,119,68]/128, the event signs [14,11,11,12], the means 16.902/16.999/16.805, and the grouped ranks 1/4, 1/8, 1/16, 1/32, 1/128.
- **Not rerunnable:** detect, verify, morphology, stress and tests (FITS or the excluded f.cache.npy).
- **Caveats:**
  - The field is a pointed observation of the target, and the search rectangle surrounds the pointing. One ~17 mJy source there is the expected result, not an anomaly. The README properly declines to identify it.
  - The permutation ranks assume exchangeable block signs. With few effective units the rank is only 1/16–1/128 (stated).
  - The per-event matched flux correlates with time (ρ=0.73) while aperture flux falls. The README does not claim variability, correctly.
  - The calibration inherits all of lifeviscal's caveats.

### lifevispoint — PASS-WITH-NOTES
- **Question:** can archive metadata (acquisition images, guide star) tie VISIR detector pixels to absolute sky coordinates?
- **Rerun:** check.py needs the excluded raw/ (TAP responses, FITS headers). Using beams.csv and the per-block offsets printed in result.txt, I recomputed every hold-out error and RMS: fixed 1.1765, guide 1.067, command 1.0832, Gaia command 1.0964, guide+command 0.9664 (0.6326/0.7663/1.347), guide+Gaia 0.9693, wrong sign 1.2983. The six-permutation RMS list also matches (true assignment first, competitor 0.993), agreeing to ≤1e-4.
- **Caveats:**
  - The archive-search counts (109/96/438/167, 38 MoveToPixel controls) and the Gaia matches cannot be checked without raw/.
  - The test uses only three standards that had been seen before (stated).
  - It is a null result, and its wording ("no absolute sky association is warranted") matches the evidence.
