# Blind referee batch: alien_stage2 (6 studies)

Referee date: 2026-12-15. All reruns used `venv312/bin/python`, ran one at a time, and ran in copies under `_scratch/`. No study folder was modified and nothing was downloaded. Raw archive inputs were not staged: AAVSO HTML pages, ASAS-SN CSVs, LCO FITS and TESS `tess15.fits`. Steps that need them are judged from the code and the saved result tables.

All six studies are about KIC 8462852 (Boyajian's / Tabby's Star). Each tests whether a candidate repeat of the 2019 TESS dip shows up in ground or survey archives. Every README explicitly says the work gives no evidence of technology or life. None presents an unexplained feature as such evidence.

| Study | Question | Headline | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| life2019 | Do AAVSO data independently show the 2019 Sep 3–4 TESS dip? | One CIVA run dominates; the star looked 9.5 mmag (R) and 16 mmag (V) fainter than baseline; matched-filter score 2.31 is below the 2.326 one-sided 1% cut; no second observer; no evidence for life | PASS-WITH-NOTES | `check.py`, `assemble.py`, `fit.py`, `challenge.py`: byte-identical (`merged.csv`, `fit.txt`, `challenge.txt`; `event.csv` matches SHA256SUMS once CRs restored). Baseline half of `track.py`: R 9.5/9.0–10.0/11.0/7.5, V 16/16/16/14/17, identical | TESS shape test (`track.py` second half) cannot run: `tess15.fits` was excluded. Evidence is one observer, below the pre-set gate |
| lifealias | Could AAVSO have detected a 1.1%, 21 h transit in the G08 window (Oct 2026), and are there 2016/2023 data? | No 2016/2023 envelope rows; 6 Oct 2026 rows in 2 visits; best score 0.796 vs threshold 2.548; mean recovery 16.55%; no detection or exclusion | PASS-WITH-NOTES | `fit.py`: `result.txt` and `period.csv` identical. Row counts of all input CSVs match `raw.txt` | `verify.py` needs raw HTML (absent). One cycle only; 4 sign assignments |
| lifeg03 | Does the G03 (1,119 d alias) repeat show up in LCO/AAVSO/ZTF/BAA data on 2016-08-10 and 2022-09-27? | LCO two-site median −1.13 mmag vs +11.64 predicted; AAVSO joint score −0.77 vs 2.25 (21.3% recovery); no repeat; formal exclusion fails | PASS-WITH-NOTES | `metric.py`, `pair.py`, `verify.py`, `shape.py`, `chroma.py` from `ap.npz`: all 7 output tables byte-identical to SHA256SUMS. Every README LCO number checked against them | `pack.py` (FITS) and `av.py` (AAVSO private) not rerunnable. "Argue against the alias" is slightly stronger than the calibration supports |
| lifejuly | Did AAVSO/ASAS-SN observations on 2022-07-04 test the W2 narrow (1035.11 d) period? | One 3-colour DUBF visit; score −0.18 vs 2.33; 4.14% recovery; the 24 h variant reaching 3.11 is a late HBB visit and is explained away; no exclusion or detection | PASS-WITH-NOTES | None possible: every script reads `../private` (AAVSO pages, Sky Patrol CSV, TESS FITS). All README numbers checked against `power.csv`, `control.csv`, `egress.csv`, `coverage.csv` | One ambiguous sentence (9.64% recovery). Fully dependent on unstaged private inputs |
| lifeoct | Was the AAVSO Oct 2026 sample able to detect or exclude the W3 transit? | Best score 1.289 vs global 3.196; exposure overlaps 230/241 centres but mean recovery only 5%; no 95% exclusion survives robustness checks | PASS | `test.py`, `blocks.py`, `exclusion.py`: outputs identical to `result.txt`, `blocks.txt`, `exclusion.txt`; SHA256SUMS all OK | `verify.py` (raw HTML) not rerun. Caveats already in the README |
| lifev3 | Do ASAS-SN Sky Patrol V3 visits show dimming at the W2n (2016) and G03 dates? | Single visits 15–21 mmag fainter at W2n/G03 2016/2022 vs ~8.5–12 mmag model; field stars and date controls show this is not significant; a lead for follow-up only, not a detection | PASS-WITH-NOTES | None possible: `test.py`/`pairs.py`/`verify.py` need `../private` (ASAS-SN CSVs, TESS FITS). Every scorecard and referee number checked against `main.csv`, `pair.csv`, `joint.csv`, `scramble.csv`, `maui.csv` | Not reproducible here. The "lead" was followed up in lifeg03 and did not repeat |

## FATAL items

None. No study's headline fails to follow from its code and result tables. No staged rerun differed by even one byte. No study presents an unexplained feature as evidence of alien life or technology.

Non-fatal reproducibility gaps (not fatal, because the raw archive files were deliberately excluded from staging):
- **lifejuly** and **lifev3**: no number could be recomputed from what is here. Their verdicts rest only on the code and saved tables being consistent with each other.
- **life2019** shape test: needs `tess15.fits`, which is absent.
- **lifeg03** AAVSO scores: need private files that are absent.

## life2019: PASS-WITH-NOTES

- **Question:** Does AAVSO photometry independently support the 2019 Sep 3–4 TESS dip (BJD 2458730.164; fixed 21 h, 1.1% trapezoid)?
- **Claim vs numbers:** All fit and challenge numbers in the README match the rerun exactly:
  - 98 in-transit points (97 CIVA, 1 UJHA); scale 0.491; score 2.31 vs 2.326.
  - 0.93 with an 8 mmag nightly term; box model 3.78.
  - Sign flips ≥ observed in 3,095/8,192; implants recovered 8,120/8,192 with 87 false alarms.
  - Noon-to-noon grouping 4.67.
  - Baselines R 9.5 (9–10), V 16; before/after 11/7.5 and 14/17.
- **Caveats a reader needs:**
  1. The "dimmer in two filters" observation comes from **one observer, one site, one night**. CIVA R and V are not independent. The pre-registered plan required two independent observers with positive support, and that gate was not met. The primary score is below the 1% cut. The README says all of this; the title and the first sentence should be read together with it.
  2. The 4.67 noon-grouping score and the whole TESS-shape test were chosen after seeing the nightly result (AMENDMENT/EXPLORATORY). They are not confirmatory.
  3. The TESS-shape numbers in `track.txt` (0.537, 781/4096, 935/4096, off-night scales) could not be recomputed, because `tess15.fits` was excluded. `replay.sh` will also fail its final `shasum -c` for that reason.
  4. Sign-flip "draws" sample only 2³ = 8 distinct patterns, so 3,095/8,192 is ≈3/8. The README acknowledges this.
  5. Minor wording: "asymmetric by 0.336 days" is each side's deviation from ±15 d. The two sides actually differ by 0.672 d (−14.664 / +15.336).
  6. The staged `event.csv` has had CRs stripped; the regenerated file matches SHA256SUMS.

## lifealias: PASS-WITH-NOTES

- **Question:** Would a 1.1%, 21 h transit in the extra gap window G08 (P = 1295.726–1295.861 d) be detectable in AAVSO data at cycles −1, +1 and +2?
- **Claim vs numbers:** The rerun of `fit.py` reproduces `result.txt` and `period.csv` exactly:
  - Six in-window rows (DFS and SJMJ, 3 colours each); SJMJ covers 241/241 periods, DFS 147.
  - 11 and 18 reference nights; peak 0.796 vs 2.548; 80 null crossings.
  - Mean recovery 0.1655, falling to 0.0878 with a doubled nightly term.
  - Cycle −1/+1 coverage margins assert that the 2016 SGEA rows and the 2023-03-20 UJHA row lie outside the envelopes.
- **Caveats:**
  1. "16.55% average recovery at the injected period" means recovery averaged over the 241-period grid, injecting at each period in turn. It is not recovery at one particular period.
  2. The non-detection is not an exclusion: 84% of injected transits would be missed.
  3. `verify.py` (raw-HTML/hash reconciliation) cannot run here. It failed with `KeyError` because there are no HTML files. Row counts in the CSVs do match `raw.txt`.
  4. The `photo.csv` here is byte-identical to lifeoct's, so the data were already inspected for W3. The README discloses this.

## lifeg03: PASS-WITH-NOTES

- **Question:** Was the 1,119 d G03 alias (led by two dim ASAS-SN visits in lifev3) repeated on 2016-08-10 or 2022-09-27 in LCO, AAVSO, ZTF or BAA data?
- **Claim vs numbers:** All five LCO analysis scripts rerun from `ap.npz` + `meta.csv` and reproduce `sensitivity.csv`, `frames.csv`, `lco_score.csv`, `pair.csv`, `shape.csv`, `field.csv` and `chroma.csv` byte-for-byte. Every LCO number in the README matches:
  - **Main result:** −1.13 vs +11.64 mmag; 24 dates with `lower` = 0; 93.0% / 12.3% at half depth; 473 pooled residuals, cut 41.27 mmag, power 0.
  - **Site × band table:** +3.19 (+2.08), −3.09 (−3.22), +0.83 (+1.27), −5.09 (−4.09).
  - **Kron and early/late:** Kron +13.23, paired Kron +2.37; early/late +5.15 / −3.92.
  - **Shape and saturation diagnostics:** shape +16.2 with 5/22 stars ≥ it, 4 same-sign stars, 5 control dates; Spearman 0.77; +9.7 → +97.9; airmass Δ 0.30–0.35; 75% peak cut gives +0.86/+0.80.
  - AAVSO numbers (−0.30, −0.71, joint −0.77 vs 2.25, 21.3% recovery, 1.34% false, 1.49%/10.2%, Oct 2025 54.7%/1.26 vs 2.98/1.64%) match `avscore.csv`/`avdates.csv`. They could not be recomputed because `av.py` needs the private AAVSO tables.
  - ZTF saturation (6 and 1 pixels) and BAA counts (882/100) match `saturation.csv`/`coverage.csv`.
- **Caveats:**
  1. The sentence "Current data argue against the alias" is slightly stronger than the calibration supports. The date-based test says the event is shallower than every injected date. The field-star calibration, though, gives a 41 mmag threshold with zero power. The pre-set exclusion gates (<1% FP, >90% power) are therefore not met. Better: "Current data do not support the alias, but cannot exclude it." The README's own next sentence and its "A formal exclusion fails" say this.
  2. The "tempting shorter feature" (+16.2 mmag nearest-visit fading) is post hoc (SHAPE.md). It is explained by saturation and brightness trends: the 75% peak cut takes it to ~+0.8 mmag. It must not be read as a signal, and the README does not present it as one.
  3. Pixel photometry (`pack.py`) needs the 311 LCO FITS frames, which were not staged. The reproduced chain starts from the packed aperture arrays.
  4. Harmless code hygiene: `common.py` carries unused constants from an earlier window (`T=t0+2*1035.11`, `BAND=["gp"]`). The analysis uses `P` from `gather.py` (G03), and `verify.py` asserts template and timing.

## lifejuly: PASS-WITH-NOTES

- **Question:** Did any archive cover the 2022-07-04 return predicted by the narrow W2 period (1035.10–1035.12 d), and could it detect a 1.1%, 21 h dip?
- **Claim vs numbers:** Every number in the scorecard, "almost fooled us" and "challenge" sections matches the saved tables:
  - **Primary (`power.csv`):** −0.18 vs 2.33; 4.14% / 0.98% / 99.67%; TESS shape 4.46%; flip_n 2.
  - **24 h and joint variants (`power.csv`):** 24 h 3.11; joint 2.71; dropping HBB −0.87; flip tail 0.5.
  - **Controls (`control.csv`):** 13 dates, 7 as deep, 1 as shallow.
  - **Egress (`egress.csv`):** B 6.33×, V 0.87×; joint rank 1 of 8 → rank 4 at 36 min; 3.71 → −0.01; a control reaches 4.11 in V.
  - **Coverage:** the ASAS-SN visit is 10.94 h early (`coverage.csv`).
- **Caveats:**
  1. **Nothing could be rerun.** `check.py`, `coverage.py`, `fit.py` and `egress.py` all read `../private`, which is not staged. The verdict rests on the code and tables being consistent.
  2. Ambiguous sentence: "Dropping that late observer gives −0.87 and joint recovery is only 9.64%." The 9.64% is the recovery of the *full* joint 24 h variant (with HBB). With HBB dropped, recovery is 4.96%. Either way, the 3.11/2.71 scores come from one post hoc variant, and the visit-level sign test gives tail 0.5.
  3. Unverifiable here: the ZTF "14.43 h" (only printed by `check.py`) and the BAA "all 100 on July 13" (only asserted by `check.py`).
  4. The conclusion, "did not settle", is a null and is worded appropriately.

## lifeoct: PASS

- **Question:** Could the public AAVSO October 2026 sample detect or exclude the paper's window-3 transit (centres BJD 2461332.2–2461337.3)?
- **Claim vs numbers:** `replay.sh`'s three diff steps reproduce exactly. Every row of the README table matches:
  - Peak 1.289 vs 3.196; 69/8192 null; 421/8192 raw injections.
  - 602/1024 exact sign swaps; 5,041/8,192 night permutations.
  - Max 16.1%; doubled noise 2.2%, box 5.6%; mean 5.04%.
  - Exclusion section: 95/32, doubled noise 58/0; largest shortfall 3.091 < 3.206; 0 survive; analytic 4.89%; 5,800/5,800 strong.
  - 56 measurements, 4 observers, 6 nights; 230/241 centres with exposure.
- The headline ("no convincing transit; too noisy to rule it out") follows directly. The README itself carries the needed caveats: Gaussian noise model, pointwise counts are not probabilities, exclusion analysis is exploratory, and the public tables lack flags.
- The only item not checked is `verify.py` (raw HTML and hashes), which needs the HTML files.

## lifev3: PASS-WITH-NOTES

- **Question:** Do ASAS-SN Sky Patrol V3 visits show 1.1%-like dimming at the W2n (Nov 2016) date and at the two G03 dates (Aug 2016, Sep 2022), independent of other archives?
- **Claim vs numbers:** Every scorecard cell matches `main.csv` (median mode) and `pair.csv`:
  - W2n 16.16/15.51/8.49/7.64; G03 2016 14.99/11.59/12.01/13.10; G03 2022 21.38/19.35/12.01/13.38.
  - 2025 −0.12/−2.34/0/0; TESS ±40 d 1.20/−1.04/5.97/4.03.
  - Referee numbers: 1 and 2 stars beating the candidate (`joint.csv` ranks 2 and 3 including the target); 13.44%/53.52% linked and 9.16%/48.24% scrambled (`scramble.csv`); 8 and 4 comparison nights.
  - LCO interpolation −0.87 to +3.56 mmag, 19–24 min gaps (`maui.csv`); leave-date noise 8.58 mmag.
- **Caveats:**
  1. **Nothing could be rerun.** All scripts need the private ASAS-SN CSVs and the TESS FITS.
  2. The positive values (15–21 mmag at G03) are single 2–3-image visits. They are not significant against field stars (13% false-trigger rate at half depth) or against the 4–8 comparison dates. The README says "no detection", and the dates are presented only as a lead.
  3. That lead was tested in lifeg03: LCO on 2016-08-10 gives −1.13 mmag vs +11.64 predicted, and AAVSO is also negative. Read the two studies together. lifev3's G03 dimming is not corroborated, and lifeg03 tells readers to stop treating it as corroboration.
  4. The positive control fails: the actual TESS 2019 ingress gives 1.20 mmag vs 5.97 expected, with 0% empirical power. ASAS-SN at this cadence could not reliably recover even the known event. This undercuts any weight on the W2n/G03 excesses. The README notes it ("fails to recover a persuasive signal").
