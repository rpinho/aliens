# Referee report: gajjar_pixels

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Which Green Bank archive spectra match the published Gajjar+21 Fig. 7 panels, for seven GC cases?
- Headline: Six of seven match every displayed scan under a fixed alignment (held-out row-rank correlations ≥0.9316; ≥0.9140 after removing temporal medians; best wrong-scan 0.0674; correct pairing wins in all 42 segments). G21-06 (panel i) fails in the last scan (0.268 < 0.50). Provenance only; no emitter claim.
- Numbers rerun: None rerun. `verify.sh` chain needs `../radio_recovery` (archive windows, PDF records), which is absent. I recomputed from the committed `G21-0x.csv` and `matches.csv`: held minima are 0.9316 (G21-03), diff minima 0.9140, wrong-max 0.0674 (G21-05), correct_order=6 for all seven, G21-06 held 0.268. All match the README.
- Referee notes: The README is candid: G21-06 failure retained; the "extra two columns + one-channel shift" rescue (0.609 on the second half) was selected after seeing the data, and is not counted; the pixel colours come from the PDF's rendered PNG→viridis index, so the "match" is to a rendering, not to the data. "Six of seven" is rank-correlation on a fixed alignment fitted on the first scan only. Fine as worded, but the pass count includes a width/offset fit per panel.

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 21 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Do public GBT archive spectra match the images in Gajjar et al. Fig 7 for the 7 Galactic Center cases?
- Headline: 6 of 7 match every displayed scan under fixed alignment (held-out corr >=0.9316; strongest wrong-scan 0.0674; correct pairing wins 42/42); G21-06 last scan fails (0.268) and is kept as failure
- Numbers rerun: ran verify.sh in scratch copy beside radio_recovery: register/shifts/width/gate all run, asserts pass, outputs hash-identical to SHA256SUMS (matches.csv held_min 0.93163 for G21-03; G21-06 0.26776; width.csv 0.609); extract.py not rerun (needs arXiv PDF, not present)
- Referee notes: Panel pixels (panels.npz) not re-derivable offline; G21-06 rescue (shift/width) is post hoc and labelled unresolved; ADJUST.md cites 0.284 vs README 0.268 for same unshifted last-scan quantity (different row subset, minor); claims provenance only, not emitter nature

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
