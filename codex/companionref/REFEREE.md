# Referee report: companionref

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Do bright peaks in the drifting feature near the on-star scans jump between 18-s integrations (mlc8/radiostability data)?
- Headline: 7 of 209 adjacent strong pairs move >4 channels (all toward higher frequency); 6 of 7 confirmed by single-bin estimator; descriptive only, "cannot establish a discontinuity in a physical source"; line-exchange simulation is offered as a counterexample.
- Numbers rerun: None. `sub.py` needs `../radiostability/band.npz` and `../mlc8/headers.json`, which are absent. Cross-checked `result.txt` against the README by hand: 238 strong, 237 agree, 7 jumps (6 of 7 in the single-bin column), 16 scans with ≥10 strong rows, fits 14/6/13/7, next-scan errors 6.76/5.64/27.34, 337 and 0 nulls, 384 scrambled, and the switch simulation 4096/4096/4096/0. All match.
- Referee notes: The wording is properly hedged (post hoc windows, descriptive only, no discovery claim). Notes: "third on-star scan" is scan 37 in the table, but scans 38/40/42 are the on-source scans in `bend` (a different target/data set, so this is unverifiable here). The "37 Hz" figure is 13 × 2.794 = 36.3 Hz. The row-count claim "rate advantage changes sign at threshold five" holds only for the threshold sweep in `result.txt`. Real-data jumps are conditional on selected windows.

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 6 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Do bright peaks in the radio_stability drifting feature jump between 18 s integrations, and does a straight-line drift carry over to the next scan?
- Headline: 7 of 209 adjacent strong pairs jump over 4 channels (one of 13 ch, about 37 Hz); 237/238 strong rows agree between estimators; fitted slope next-scan error median 6.76 ch vs 5.64 fixed 0.14 Hz/s vs 27.34 flat; jumps reproducible by two-line brightness switching
- Numbers rerun: Reran sub.py (needs ../mlc8/headers.json and ../radiostability band.npz/family.txt): output identical to result.txt (all counts, fits, jumps, simulations)
- Referee notes: Descriptive and post hoc (windows chosen after seeing peaks; EXTRA checks added after jumps seen); fitted slope does not beat fixed slope at threshold 7 (fixed 0.14 Hz/s is better), so the carry-over evidence is weak/mixed (README shows this); the statement that the rate advantage changes sign at threshold five is loose (sign flips between thresholds 5 and 7 in result.txt); jump direction wording depends on frequency-axis convention; no source claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
