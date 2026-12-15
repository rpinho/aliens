# Referee report: bend

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Does a constant-rate drifting transmitter explain three visits (scans 38/40/42, HIP 116215 candidate)?
- Headline: Middle visit is ~19 Hz below the straight-line prediction; Earth motion from any fixed direction explains ≤2.81 Hz; at least 6.92–7.98 Hz (2.5–2.9 channels) of per-visit error is needed. "Evidence favors interference"; not a transmitter or artificiality claim.
- Numbers rerun: None. `bend.py` reads `../painter/{headers.json,spectra.npz,…}`, which is absent. Cross-checked the committed CSVs by hand: (bend−sky)/2 = 7.980 and 6.920 Hz (OK); in `matched.csv`, 12 consistent rows have all >1 ch, 10 >2 ch, 8 >3 ch (matches text); 4 inconsistent rows (OK); the 5th disjoint triple is 3.353 ch (OK).
- Referee notes: The arithmetic is internally consistent and the wording is appropriately hedged: post hoc, exploratory, no probability, drift-rate changes/blends/peak errors are listed as alternatives. FAIL is only because the underlying spectra and velocity inputs are not present. Reader caveat: the disjoint triples were selected for large discrepancy. A reader should also note that the "6.92 to 7.98 Hz" bound is a model-dependent floor (first-order Doppler, fixed reference frequency).

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 6 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can a constant-rate drifting transmitter at one fixed sky direction explain the three on-source visits (scans 38/40/42) near HIP 116215?
- Headline: Middle visit is about 19 Hz below the linear prediction; Earth motion gives at most 2.81 Hz; at least 6.92-7.98 Hz (2.5-2.9 ch) of frequency error needed; evidence favors interference
- Numbers rerun: Reran bend.py with ../painter: printed values and centers.csv/matched.csv/disjoint.csv byte-identical; script internal asserts passed; painter SHA256SUMS OK
- Referee notes: Post hoc, reused data; first-order Doppler and fixed reference freq; changing drift rate/overlapping lines/peak-estimator error not excluded (README says so); disjoint-triple test deliberately selects large discrepancies (disclosed); no probabilities; no alien claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
