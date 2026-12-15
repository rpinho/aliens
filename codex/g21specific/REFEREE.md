# Referee report: g21specific

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Does a second, nearby radio line explain the G21-07 comparison-beam pass reported in g21blind?
- Headline: The last C09 comparison scan (score 1.747) has 77 of 80 samples within 2 channels of a neighbouring fitted track, so it cannot separate the two lines. At fixed nominal frequency and drift, 1.40% (C11) and 2.34% (C09) of translated tracks score at least as high; no case passes the strict top-1% requirement in both fields. "No evidence for a technological signal."
- Numbers rerun: Partial. `controls.py` (synthetic) ran in about 8 s: [2048, 0, 4, 0], i.e. 2048 of 2048 positive passes, and 4 of 2048 nominal-only passes as stated. `read.py` and `proximity.py` need `../radio_recovery` windows, which are absent. Cross-checks of CSVs: `overlap.csv` scores 0.484 and 1.747 (OK); `fixed.csv` G21-07 width 5 rivals 0.0140 and 0.0234 (≈1.40%/2.34%) and local40 0.2 = 8 of 40 (OK).
- Referee notes: This is a deflationary re-test of g21blind, and the wording is appropriate. Reader note: it **qualifies g21blind's G21-07 headline** ("2 of 3 at the listed frequency and drift"). A pass at the listed track may reflect the neighbouring line, and the neighbouring track was chosen after looking at the data. The 77/80 figure cannot be recomputed here. Nominal-only 4/2048 false passes means the pass rule is not zero-FPR.

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 11 files. Absolute local paths: none found; no scrubbing edits were needed.

Excluded (not published):

| file | bytes | SHA256 | reason |
|---|---|---|---|
| beam.png | 130397 | 8b340e452105c7eb87da2983a03f1b9f733def21e7643d5702949157efb9bc9f | image of archive data (raw power waterfall) |

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Is the tabulated G21-07 line (and the 6 others) exceptional versus translated tracks, and is the last comparison scan separable from a neighbouring line?
- Headline: Final G21-07 comparison scan cannot separate two lines (77 of 80 samples within 2 channels of the neighbouring track); fixed-line ranks 1.40% (C11) and 2.34% (C09) so no item passes top-1% in both fields; no evidence for a technological signal
- Numbers rerun: reran controls.py, read.py, proximity.py in scratch copy beside radio_recovery: controls 2048 0 4 0 (matches README 4/2048 nominal-only); fixed.csv and overlap.csv byte-identical; SHA256SUMS OK
- Referee notes: README embeds beam.png which is not in the folder (plot.py regenerates; not rerun); neighbouring track chosen post hoc (stated); depends on sibling radio_recovery; wording is null/hedged and does not claim alien origin

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Still excluded: `beam.png` (a figure image) is still left out; the README embeds it.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
