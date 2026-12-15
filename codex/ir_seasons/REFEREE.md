# Referee report: ir_seasons

**Verdict: PASS-WITH-NOTES**

**Question.** Did Hestia-2's long-wavelength colours (D5/D4 and D6/D4, at fixed wavelengths 2.90, 4.05 and 4.70 µm) grow between the first and last observing seasons, beyond what field comparison stars show?

**Headline.** "No." D5/D4 rose by 5.7–6.5%, under the pre-set 10% cut. D6/D4 rose by 13.4–15.3%, but "some ordinary comparison stars had equally large or larger changes", so the growth claim is not made.

**Numbers rerun.** `replay.py` (0.2 s) passes all its internal asserts. It regenerated `results.csv`, `shared_controls.csv` and `controls.csv`, all byte-identical to the shipped files. Confirmed: D5 changes 1.0568–1.0654, D6 changes 1.1341–1.1526, 94 eligible controls, recovery 3,080 → 3,991 of 4,096 (threshold 3,892), 0 flags in random, noisy and scrambled draws, static-spectrum simulation ≤1.002, and the overall pass flag is False.

**Referee notes.** (1) The negative conclusion is sound because D5 fails the 10% cut in all four branches. (2) The sentence about D6 is only partly accurate. Field maxima are larger than the target in 3 of 4 branches (linear_psf 1.15166 vs 1.15162, a near tie). In quadratic_psf the target (1.1526) exceeds the field maximum (1.1425), so "equally large or larger" does not hold in every branch. The statement is true only of the joint criterion. (3) The first analysis failed calibration at 3,080/4,096 and the method was changed (AMENDMENT.md) before the target was read. The shared-spectrum model may suppress real changes in spectral shape, so a null here is weak evidence of no change. (4) "A broad long-wavelength excess is present in all three seasons" is not tested in this folder. It rests on the ir_nod3 season results (all pass), which were checked. (5) Inputs are copied from `ir_broad` and not traced. (6) Exploratory, post-hoc and on the same field.

## Amendment 1 restage

The first blind pass gave **FAIL (cannot be rerun here)**: `replay.py` aborts: `field.csv` (peer photometry; README says measurements are "from ir_broad") is not in this folder nor in ir_broad. Not regenerated. From shipped results.csv: change D5 1.0568–1.0654 (+5.7–6.5%), D6 1.1341–1.1526 (+13.4–15.3%); field_max D6 1.152 (PSF linear), 1.242/1.234 (aperture) — i.e. comparison stars match or exceed in 3 of 4 D6 variants (not the quadratic-PSF one); recovery 3991/4096 with 94 eligible and 0 flags in field/random/noise/shuffle; static simulation <0.2% variation. All consistent with README.

That failure was caused only by staging leaving out a file the claim rests on, so `field.csv` was restaged from Codex's bundle (one result file, under 5 MB; study under the 10 MB cap) and the study was refereed blind again, once. The verdict above is from that second pass.

## What was excluded from staging and why

Nothing: every file in Codex's bundle was staged.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
