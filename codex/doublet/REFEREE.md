# Referee report: doublet

**Verdict: PASS-WITH-NOTES**

- Question: Is the 7847.5 Å line in target 39628465707682391 a single line (Hα) or a blended [O II] 3727/3729 doublet at z ≈ 1.105?
- Headline: A single line fits best. The [O II] doublet at the 0.35 ratio boundary fits nearly as well (Δχ² = 1.06). Weak companion lines mildly favour Hα at z ≈ 0.195, but neither assignment is secure.
- Numbers rerun: `compare.py`, `ratios.py` and `secondary.py` all run in well under 1 minute each. They reproduce `doublet.csv`, `ratios.csv` and `secondary.csv` exactly (diff and cmp identical). Ratio-scan Δχ²: 1.06, 4.52, 11.43, 24.97 and 14.97 at ratios 0.35, 0.5, 0.7, 1.0 and 1.5. Variant range 0.53–2.26 (joint fits). The noiseless injection asserts pass. Hα companions: 4.35, 2.38 and 2.52σ for [O III] 5008, Hβ and Hγ, and 0.63 for [O III] 4960. [O II] model: 0.78, 0.20 and 0.95σ. Redshifts z ≈ 1.1055 and 0.1954 check out.
- Referee notes: (1) Δχ² is a residual comparison, not a detection probability. The report says so. A Δχ² of about 1 means the data cannot reject the doublet, so only "single line fits at least as well" is supported. (2) Per-visit Δχ² is not uniform in `doublet.csv`. Visits 138267 and 138141 slightly prefer the doublet (−0.20 and −0.33). The preference comes from visit 138140 and the joint fit. The text does not mention this. (3) The ratio-0.2 control gives Δχ² = −0.64, with the doublet better. It is outside the allowed 0.35–1.5 range, and the report calls it a numerical control. (4) The "favor Hα" statement rests on the [O III] 5008 line (4.4σ) plus marginal Hβ and Hγ. The Hα hypothesis was selected after inspecting the same data, with no trials correction. Hγ > Hβ is odd for Hα. [O II] predictions have unknown intensities, so null results at their positions do not exclude it. Treat it as suggestive only. (5) [O III] 5008 is 4.35σ here and 4.56σ in `desi/REPORT.md` for the same line. The two analyses use different continuum and template settings. (6) Scattered light from β CrB is acknowledged. Nothing here supports a technosignature reading, and the report does not make one. (7) The scripts need the sibling `desi` folder (`coadds.npz`, `epochs.npz`), which is present.

## Amendment 1 restage

The first blind pass returned **FAIL (not checkable here); content consistent** because `desi/epochs.npz` had been left out at staging (only one array file per study was staged at first; this study reads it from the sibling `desi` folder).
Under Amendment 1, `desi/epochs.npz` (2.3 MB, SHA256 b57db1e4d53f3e1beebd53d028607ee81fac571002cc489d7875c8098a024c8b) was restaged into `desi/`, its SHA256SUMS line restored, and the study was refereed blind again once. The verdict above is from that second pass.

## What was staged and excluded

Staged 8 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
