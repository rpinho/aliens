# Referee report: ir_field_check

**Verdict: PASS-WITH-NOTES**

**Question.** Do 128 repeated comparison stars support the illustrative 50 mas centroid noise, absence of flux-linked position shifts, and a low false-alarm rate for the red-variable positional screen?

**Headline.** A 50 mas noise scale holds for the field median only after local ensemble correction (W2 41.5 mas, W1 21.6 mas). Flux-linked shifts are small but not shown to be absent. A false-positive rate for genuine red variables cannot be measured, and about 299 independent negatives would be needed to bound it below 1%.

**Numbers rerun.** `run.sh` (NumPy 2.5.5, 4.7 s) regenerated all 11 files in `results/`, each byte-identical to the shipped copy. README figures checked against the CSVs: precision rows including the ≤50, ≤20 and ≤10 mas counts of 128/80, 46/11 and 0/0; magnitude bins 19.95, 26.98 and 55.01; split bank 41.53; max field median 19.98 → 2.66; p = 0.0546, 0.0614, 0.0732, 0.0278 and raw 0.0002 → 0.402; 50.52 mas 95th percentile; overlay rates and bootstrap intervals; required samples 299, 5083, 10166 and 2995.

**Referee notes.** (1) The README is candid that the false-positive question is unanswered: the controls include zero red variables, so the 0/12,775 co-location result is a conditional sensitivity check on injected curves, not a field false-positive rate. (2) The 50 mas claim is brightness-dependent: 48 of 128 corrected W2 sources exceed 50 mas, and faint stars (W2 ≥ 11.5) have a median of 55 mas. Raw W2 is 53 mas and fails. The corrected precision is conditional on the leave-one-out correction. (3) The flux-shift tests are not significant at 0.05 (p = 0.055 and 0.061) and become weaker under dependence-aware attacks (0.073, 0.028). The README states that this does not show the biases are absent. (4) The color table duplicates the same visits. (5) The commit IDs (7a5ccd6, 54e2565) and the `prepare.py` reconstruction need external folders and could not be checked. (6) The stress-test flag rates are simulated and not evidence about any target.

## Amendment 1 restage

The first blind pass gave **FAIL (cannot be rerun here)**: `run.sh` aborts immediately: `controls.csv` (the 128-star visit table that field.py/model.py/adversary.py read) is not in the folder, and README's "All inputs for replay are local" is not true. Its source (`prepare.py`) needs infraredmotion/ and infraredcolor/ files (infraredcolor/ is outside this batch). Nothing was regenerated. Spot-checks of shipped results only: precision.csv (corrected all W1 21.63, W2 41.48, W2 bright/mid/faint 19.95/…/55.01, raw scan gap 435.2→17.9), global.csv (max

That failure was caused only by staging leaving out a file the claim rests on, so `controls.csv` was restaged from Codex's bundle (one result file, under 5 MB; study under the 10 MB cap) and the study was refereed blind again, once. The verdict above is from that second pass.

## What was excluded from staging and why

Nothing: every file in Codex's bundle was staged.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
