# Referee report: g21blind

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Do seven Galactic Center GBT candidate lines (G21-01…07, 4199.527 MHz etc.) reappear in comparison pointings (C09) after fitting only the nominal (C11) scans?
- Headline: G21-07 shows the clearest shared signal: C09 comparison mean 2.78 with 3/3 scans >0.45, and 2/3 at the exact tabulated frequency and drift. G21-05 passes only with a re-fitted line (0/3 at listed values; unresolved). Interpreted as interference; "cannot identify the transmitter."
- Numbers rerun: Partial. `controls.py` (synthetic) ran in about 10 s in a temp copy: 2048 of 2048 injected tracks pass and 0 of 2048 for each of noise, scrambled and nominal-only (matches README). `score.py` and `stress.py` need `../radio_recovery/windows.npz`, which is absent. I cross-checked the committed `scores.csv` and `stress.csv` against the README. G21-05 is 1.661/1.598 with 3/3 scans >0.45 and 0/3 at listed values; G21-07 is 3.122/2.782, 3/3 and 2/3 at listed values; offsets 23 and −10 channels give 64 Hz and 28 Hz. All match.
- Referee notes: The README is carefully worded: same-RFI interpretation, no celestial claim, translation count "cannot serve as a discovery probability". Notes: the wider fit for G21-07 has the opposite drift sign to the tabulated value, so the identity of the fitted line is uncertain; the success criteria were pre-registered in PLAN.md, but the follow-up (STRESS.md) was designed after the two successes; simulations use cleaner lines than the real data. The raw filterbank files are not included (only `records/*.json` metadata), so none of the real-data numbers can be regenerated from this folder.

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 62 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does the nominal-beam G21 line track (GBT, 7 candidates) reappear in comparison pointings when fit on nominal scans only?
- Headline: G21-07 clearest evidence of a signal shared across pointings (3/3 comparison scans >0.45; 2/3 at exact listed freq/drift); G21-05 unresolved; other 5 fail; consistent with interference, cannot identify transmitter
- Numbers rerun: reran score.py and stress.py on scratch copy with ../radio_recovery/windows.npz: scores.csv and stress.csv byte-identical; SHA256SUMS OK; controls.py not rerun (README control counts 2048/0/0/0 echoed by g21specific controls rerun only)
- Referee notes: Post hoc follow-up (STRESS) shows G21-05 fails at listed freq/drift (0/3) and fitted line is 64 Hz off; G21-07 fit drift sign differs from tabulated and fit starts 28 Hz away; README states these. Needs sibling radio_recovery/windows.npz (present). Translation count is not a probability (stated). Wording appropriately hedged; sibling g21specific shows G21-07 final scan overlaps a neighbouring line

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
