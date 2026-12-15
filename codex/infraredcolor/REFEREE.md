# Referee report: infraredcolor

**Verdict: PASS-WITH-NOTES**

- Question: Did Hestia-2 (K dwarf, TIC 387517877) redden as its WISE flux rose, and does independent TESS optical data show real variability?
- Headline: Yes: W1−W2 changes by 0.235 mag vs 0.155 for the largest of 128 control stars; ΔW1/ΔW2 = 0.69 → ~899 K (883–919 K leave-one-out); a scaled star (1.25), 4700 K blackbody (1.64) and cool-spot models (1.75–1.82) don't match. TESS range exceeds all controls in 5 of 7 sectors; no stable period. "Warm dust is a plausible explanation… no reason to infer technology."
- Numbers rerun: Full rerun (`replay.py` on a temp copy, a few seconds; SHA256 OK; ended "Verified color, TESS and ZTF checks"). Reproduced: 129 paired objects; control median/p90/max W1 0.035/0.065/0.107, W2 0.052/0.118/0.145, colour 0.053/0.113/0.155; Hestia-2 0.292/0.521/0.235 (`colors.csv`); slope 0.6923; 899.4 K; omit-one 882.7–918.6 K; ±0.05 mag calibration 865–936 K; grey 1.246; stellar 1.64; spot 1.75–1.82; W2-optical rank −0.87/−0.90 (g/r) and adjusted −0.73/−0.81, ±30 d −0.51/−0.47; TESS 14.69 d closest bin; sector ranges 2.47 % in S4. All match the report.
- Referee notes: Wording is well hedged. Notes: (1) "a unique or constant dust temperature is unwarranted"; the slope is set by two brightness states and splits as 1.10 before vs 0.59 after 2017. (2) Hestia-2 is redder than controls, but the controls were selected for astrometric quality, so a colour-dependent instrumental effect is not fully excluded. (3) TESS misses the IR visits by ≥14.7 d, so dips→flares causation is untested; the optical–W2 anticorrelation rests on ten visits and 10 cyclic shifts and weakens to −0.5 with ±30 d. (4) The ZTF/NEOWISE tables come from the ULKER22 note, so not independent of it. (5) The ZTF g correlation (+0.40) is close to the best control (+0.38). (6) Target identity (Gaia ID, the archive naming "DR4" vs "DR3") is asserted from the cited note and can't be rechecked offline.

## What was staged and excluded

Staged 40 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
