# Referee record: mlc8_late

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL** (blind referee, batch 02)

* Question: Do two frozen straight-line predictions (early-star fit, +0.13454 Hz/s; target-only fit, +0.14382 Hz/s) hold in the six later MLc8 scans?
* Headline: Neither passed: early fit 2.59 (19/3010 shifts as strong), target-only 1.02 (462/3010), both 3/6 positive scans, 21/64 paired flips; cannot show the signal stopped or changed source
* Numbers rerun: Scratch copy with mlc8 sibling: tests.py, regress.py, sensitivity.py run; sensitivity -> SENSITIVITY.txt identical; tests output matches RESULTS.txt lines (2048/2048/2048/2048 planted; scrambled/noise/random-paired 1/15/667/1; exact-scan 2048, 9 noise, 8 reshuffled, 0 stationary). replay.py fails: ../mlc8/window.npz absent. Shipped RESULTS.txt read: early 2.5907 (ge 19), fit checks match mlc8 tests.csv (target-only late 1.015, 462)
* Referee notes: The 18-file late numbers, positive-scan votes and paired test were not regenerated. Calibration notes: scrambled-label control passes 15/2048 and noise 667/2048 in the first-stage screen (the "one nominal detection" statement refers to the final combined gate) - consistent with README but the first-stage screen is leaky. Wording is conservative; scores are MAD-scaled, not Gaussian significance; random-draws shuffles are stress tests, not false alarm probabilities (README says so).
* FATAL item: mlc8_late** - ../mlc8/window.npz missing; the 18-scan late scores (2.59/19, 1.02/462) not regenerated (control simulations do reproduce).

## Staging

Nothing was excluded.

Amendment 1 not applied: `replay.py` needs `../mlc8/window.npz` (15,800,955 bytes), over the 5 MB limit.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Do two frozen linear forecasts (early-star fit; compact target fit) predict the HIP62207 MLc8 line in six later scans 39-44?
- Headline: Neither forecast passed (scores 2.59 with 19/3010 shifts >=; 1.02 with 462/3010); cannot show signal stopped
- Numbers rerun: Reran replay.py with sibling mlc8 bundle in scratch copy (~3 s): output byte-identical to RESULTS.txt (18 scans); no SHA256SUMS in folder so none checked
- Referee notes: README says both fits got 'three positive scans of six' but RESULTS.txt shows 4 positive centered scores for the early fit (0.24/-2.80/29.98/19.77/6.94/-1.56) and 3 for compact; 3 is the vote count (vs median of shifted tracks) not positive count; no SHA256SUMS; needs sibling ../mlc8 dir; negative result is honestly worded; controls are synthetic white noise

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
