# Referee report: gajjar_extra

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Is there raw Green Bank data behind the published 4,199.501373 MHz example (Gajjar+21 Fig. 7a), and does a constant-drift line fit it across the six scans?
- Headline: Yes. Each segment matches its predicted scan best (correlations >0.991; ≥0.979 after removing persistent channel brightness; 2,048/2,048 planted cases recovered, no scrambled hits). The simple drift test **fails**: ~200 Hz jump mid-visit, slope +0.050 vs printed −0.010 Hz/s; 220/4096 near-parallel pairings are indistinguishable. "Cannot identify a common emitter."
- Numbers rerun: Partial. `sh verify.sh` in a temp copy: SHA256SUMS OK; track controls [4096, 220, 0] (matches "220 of 4,096"); image controls [2048, 0, 0, 2048]. It then stopped with `ModuleNotFoundError: sig` (needs `../radio_recovery`). The 71/4096 shuffled-pairing count (limit 40) is therefore not rerun; the asserted counts are in robust.py. `results.json` shows min corr 0.99115, min diff 0.97908, slope 0.050376, passed=false (matches README).
- Referee notes: The wording is honest about the failed test. The README claims "matching raw data in all six scans" via a PDF-colour extraction (`extract.py`), but the SHA-verified PDF and the radio_recovery records are not in this folder, so the identification of data with the figure can't be re-derived. The 6×16-pixel data (window.npz) are present. The first-segment-only match is reused in the later tests. The negative result survives either way.

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 14 files. Absolute local paths: none found; no scrubbing edits were needed.

Excluded (not published):

| file | bytes | SHA256 | reason |
|---|---|---|---|
| panels.npz | 20916 | 1c4bd1230153c638a82f46430f3162ef3bb6713a87ded956ece8cfea26181eab | npz/npy beyond the one allowed per study (rule: one array file up to 5 MB) |

SHA256SUMS: the lines for the excluded files above were removed so `shasum -c SHA256SUMS` passes on what is published.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Is the Gajjar et al. Fig 7(a) 4199.501373 MHz example recoverable in raw GBT data, and does a drift test link it across scans?
- Headline: Raw data match all six scans of the figure (min held-out corr 0.991; differenced 0.979), but simple drift test fails (slope +0.050 vs printed -0.010) and robust test failed its own null control (71 vs limit 40) so no emitter identification
- Numbers rerun: ran verify.sh in scratch copy beside radio_recovery: controls and robust.py asserts pass, results.json/residuals.csv regenerated with matching SHA256 before and after; acquire.py and extract.py not rerun (need unavailable ../../radio_recovery/deliver tree and the arXiv PDF)
- Referee notes: Negative/null result honestly reported; provenance match relies on image-derived panels.npz (extracted from PDF, SHA-pinned) and cannot be re-derived offline; the claim that the scorecard has no row within 2 kHz was only checked via score.csv in radio_recovery

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `panels.npz` | 20916 | 1c4bd1230153c638a82f46430f3162ef3bb6713a87ded956ece8cfea26181eab | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
