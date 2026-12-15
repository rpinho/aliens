# Referee report: desi

**Verdict: PASS-WITH-NOTES**

- Question: Are the four released DESI "repeat narrow lines" (8012, 8378.4, 7847.2, 4323.2 Å) evidence of anything artificial, or ordinary spectra?
- Headline: The 4323 Å repeat vanishes after stellar-template subtraction. The other three each have a plausible redshifted-galaxy explanation (companion lines at predicted wavelengths). The 7847 Å target is probably contaminated by scattered light from β CrB. None of it is affirmative evidence of an artificial source.
- Numbers rerun: `replay.py` ran in 5 s. It verified all 9 visit fits and 4 coadd fits against `line_stats.csv` (atol 1e-5). It reproduced the companion scores 4.49, 4.66 and 4.91, the per-visit scores, the 22/22 positive-secondary count, and 3, 2 and 3 of 1200 shifts at or above the score, with 0 after trimming. I checked these stored tables by hand and they match the text: 4323 Å 7.65/2.54 → 4.91/−0.12, halo counts 20/71, 4/212, 0/489, trimmed scores 3.68/3.61/3.34 against maxima 2.49/2.59/2.51, and cross-assignment ≤0.89.
- Referee notes: (1) The companion-line pattern was chosen after viewing a wider sweep. The two models and the six-line statistic were also chosen after inspection, and the same data are reused. The scores are diagnostics, not significances, and the report says so. Do not read "3/1200" as p = 0.0025. (2) The 7847 Å case is the weakest. The third visit has a score of 0.61 and only 3 of 6 positive secondaries. [O III] 4960, [O II] and [N II] have little support. Hγ is stronger than Hβ. The report states these cautions. "Plausible galaxy" is the most the data support. (3) For 8378 Å, [O III] 4960 is only +1.02σ. For 8012 Å, the 8400 Å spike in one exposure is retained. (4) The scattered-light argument (Spearman −0.98/−0.76/−0.98, n = 18) uses a match window chosen after inspection. The foreground-subtracted scores neglect the uncertainty in the foreground. (5) `same_fiber.csv` and the "0/233, 0/231, 1/230" same-fiber control cannot be rebuilt here. They need the unarchived `forced.npz` cache (README says so). Treat them as unchecked. (6) The Doppler shifts are ≤0.0064 Å, so local and celestial origins cannot be told apart this way. The report says so. (7) The raw FITS downloads (`get.py` etc.) were not rerun because there is no network. Only the compact `.npz` replay was checked.

## Amendment 1 restage

The first blind pass returned **FAIL (replay not runnable); content looks PASS-WITH-NOTES** because `desi/epochs.npz` had been left out at staging (only one array file per study was staged at first; this study's own replay needs it).
Under Amendment 1, `desi/epochs.npz` (2.3 MB, SHA256 b57db1e4d53f3e1beebd53d028607ee81fac571002cc489d7875c8098a024c8b) was restaged into `desi/`, its SHA256SUMS line restored, and the study was refereed blind again once. The verdict above is from that second pass.

## What was staged and excluded

Staged 45 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
