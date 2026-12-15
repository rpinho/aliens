# Referee report: franz_match

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Does a commented-out fifth filename in Franz+22's arXiv source (TIC459942762, 11,109.661172 MHz, +0.08 Hz/s; scorecard F22-04) correspond to a Green Bank observation with a recoverable radio track?
- Headline: Star, date (21 Dec 2019 06:56) and coordinates (<0.001°) match. The nominal track fails (best line mean 0.21 < 0.75). A different line 4,783 Hz lower was fitted post hoc (+0.078754 Hz/s; off-target errors 1.96/1.82/2.33 Hz) and is attributed to likely interference; 828/2048 nearby start windows pass. No classification changed.
- Numbers rerun: None. `analysis.py`/`wide.py` need `../radio_recovery` (absent). From committed files: `wide.csv` slope 0.078754, intercept −4783.35 Hz, max errors 1.964/1.824 Hz (matches); `results.json` nullPass 828 (OK), synthetic controls [2048,0,0,0]; `inventory.json` lists four active image files plus the arXiv listing. The "0.21" nominal best-line mean can't be matched to `results.json` (its per-scan scores are for a different, fixed line with `on`=false).
- Referee notes: Wording is cautious: the fifth filename is a "lead", the 4,783 Hz line is post hoc and outside the original ±2 kHz tolerance, no trial-corrected significance. Reader notes: the broad shuffle control admitted 337/4096 (nearly stationary lines survive time shuffles), and the narrowed 0.06–0.10 Hz/s control was fixed after the line was seen; the off-source maxima aren't an independent sample. The PDF/arXiv source can't be rechecked offline.

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 11 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does Franz et al. 2022 candidate F22-04 (TIC459942762, 11109.661172 MHz, +0.08 Hz/s) correspond to a printed panel and a real radio track in the archive scans?
- Headline: Star/session match (06:56:18 UTC 21 Dec 2019, coords within 0.001 deg) but the figure entry is commented out in arXiv v1 source (4 of 5 printed); nominal track fails (target score 0.21 vs 0.75 required); a different line 4783 Hz lower fits exploratory slope +0.0788 Hz/s across off-source scans, favouring interference
- Numbers rerun: Reran verify.sh with ../radio_recovery: SHA OK, provenance asserts, controls 2048/0/0/0, results.json identical, wide.csv fits (peak max 2.33 Hz, centroid 1.56 Hz), broad control 4096/337/0 and restricted 4096/0/0, 828 passing windows/104 starts all reproduced
- Referee notes: extract.py (arXiv source and journal PDF) not rerunnable offline so the printed-panel count (4) and commented-out line rest on inventory.json as shipped; the omission reason is unknown (README says so); 4783 Hz line fit is post hoc after seeing the maxima and off-source maxima are not independent; crowded band (828/2048 windows pass) so no trial-corrected significance; no alien claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
