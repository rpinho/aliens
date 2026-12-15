# Referee report: allsky

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Can nine narrowband peaks (scans 27–33,35,37) be one steady fixed-sky tone given Earth motion, with/without frequency inversion?
- Headline: Recorded sign misses by ≥36.57 Hz (all 9, horizon 0°); inverted sign 3.15 Hz (~1.11 ch). A counterexample to "sign is immaterial"; no source claimed.
- Numbers rerun: None. `solve.py` reads `../mlc8/{headers.json,window.npz}`, which is absent; README also links absent `../radioref`, `../radiostability`. Only `log.txt` is present, and its numbers match the README table (36.573/3.147/28.322/35.020/0.751).
- Referee notes: Wording is appropriately modest (post hoc, no independent validation, no source inference), so FAIL is for reproducibility only. It would be PASS-WITH-NOTES if mlc8 were supplied. The 1.11-channel inverted fit is also within the 2–4 channel tolerances the README itself says admit it.

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 4 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can a steady sky source (direct or frequency-inverted about 1725.5859375 MHz) fit the nine on-star plus earlier peaks via Earth motion, with all epochs above horizon?
- Headline: Recorded sign misses by at least 36.57 Hz (about 12.9 ch) vs 3.15 Hz (1.11 ch) inverted; one-channel tolerance rules both out, 2-4 ch admits inverted; no source inference
- Numbers rerun: Reran solve.py (needs ../mlc8 window.npz; sha asserts inside) - log.txt reproduced exactly incl. 4096 recovery/0 shuffles and all 16 solve rows
- Referee notes: Post hoc (plan written after peaks known); same 9 peaks used for fit and test (no validation sample); treats peaks across tens of degrees of telescope motion as one tone; README itself states no inversion is known and no physical inference; wording appropriately hedged

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
