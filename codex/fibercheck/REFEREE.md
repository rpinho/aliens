# Referee report: fibercheck

**Verdict: PASS-WITH-NOTES**

- Question: Does the 8378 Å line's change between visits 124142 and 124035 behave like light from the northern neighbor galaxy (0.18" E, 1.25" N) or from the star, given fiber positions and seeing?
- Headline: The two visits cannot locate the source. The measured continuum-normalized ratio is 1.37 against a predicted 1.00 (on-star) and 0.93–0.96 (neighbor). The mismatch is modest (1.78σ on-star, ~2.0–2.2σ neighbor) and a 0.05" pointing shift can erase it. The galaxy stays a testable possibility.
- Numbers rerun: `check.py` ran in a copy with `desi` and `imaging` alongside, finished within the limit, and reproduced `amplitudes.csv` and `ratio.csv` byte-for-byte. Ratio (4.886/1.0744)/(3.571/1.0730) = 1.37. Predictions: compact 0.928, extended 0.959 (β=3.5). Z = 1.78 on-star; 2.20 and 2.01 for the neighbor. The five other features sum to 7.09 on-star and 6.52 compact.
- Referee notes: (1) The ±0.05" sensitivity is one-sided. The sign that gives 1.20 is `extra=+0.05` (z 0.75), and the opposite sign gives 0.72 (z 3.56). REPORT's "+0.05 on one visit and −0.05 on the other" doesn't say the direction matters. (2) The quoted neighbor residual range 2.01–2.20 covers β=3.5 only. Across all β and kinds at nominal settings it is 1.99–2.35. Predicted ratios of 0.90–0.96 do hold. (3) The sensitivity grid also has `offset=0`, which gives 0.81–0.88 and z up to 2.9. REPORT doesn't mention it. (4) Each visit's line amplitude is only 7–10σ, and the 1.78σ ignores continuum error and systematics. No test statistic or p-value is given, and the REPORT says so. Treat this as inconclusive and exploratory, not as evidence for either origin. (5) The two visits were reused, with the post-hoc plan in PLAN.md. (6) REPORT links `../oxygen/REPORT.md` for the 30.43 km/s width, and that folder isn't present, so the width is only a hardcoded input to `check.py`. (7) The fiber-diameter citation points to a stellar-reddening VAC page, which is an odd source for the 1.5" fiber size. The 1.5" in the REPORT is the DESI fiber diameter, but the code actually uses a 0.75" aperture radius. (8) The "five other features pull the other way" claim rests on 7.09 vs 6.52, a weak difference. Two of the features overlap. (9) No alien or technosignature claim is made.

## Amendment 1 restage

The first blind pass returned **FAIL (not checkable here; low-severity)** because `desi/epochs.npz` had been left out at staging (only one array file per study was staged at first; this study reads it from the sibling `desi` folder).
Under Amendment 1, `desi/epochs.npz` (2.3 MB, SHA256 b57db1e4d53f3e1beebd53d028607ee81fac571002cc489d7875c8098a024c8b) was restaged into `desi/`, its SHA256SUMS line restored, and the study was refereed blind again once. The verdict above is from that second pass.

The first Amendment 1 run was given only `desi` as a sibling and returned FAIL for the missing in-batch `imaging` folder (a setup error on our side, not a staging gap). It was rerun with `desi` and `imaging` present; that run gave the verdict above.

## What was staged and excluded

Staged 5 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
