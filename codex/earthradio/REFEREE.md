# Referee report: earthradio

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: What does Earth's motion predict for the HIP 62207 candidate across the three on-star scans?
- Headline: Observed rise +218.33 Hz in 1518 s vs −172.86 Hz expected for a fixed barycentric tone from the pointing direction (168–178 Hz under perturbations); needs ~0.045 m/s² extra acceleration; free direction can reach 271 Hz; no source identification.
- Numbers rerun: None. `check.py` reads `../mlc8/` (headers.json, peaks.csv), which is absent. `result.txt` matches the README (218.334, −172.864, 270.69, gap −52.36). I checked by hand that (218.33+172.86)/1.7249 GHz × c ≈ 68 m/s over 1518 s ≈ 0.045 m/s².
- Referee notes: The wording is well hedged, with explicit assumptions (same feature in all three scans, stable frequency axis, fixed direction). The 3-peak sample is not independent of the identification of peaks. Caveat: with a free direction the 271 Hz maximum exceeds the observed 218 Hz, so the result excludes only the fixed-pointing-direction case. Would be PASS-WITH-NOTES with mlc8 present.

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 5 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Is the 218 Hz rise in HIP 62207 peak frequency across the three on-star scans consistent with a constant barycentric frequency from the pointing direction?
- Headline: Observed +218.33 Hz vs Earth-motion prediction -172.86 Hz (stress 168-178 Hz decline); implies 0.045 m/s2 extra acceleration if all Doppler; cannot identify source
- Numbers rerun: Reran check.py (needs ../mlc8 headers.json/peaks.csv, SHA256SUMS OK): output identical to result.txt incl. astropy vs projected vs spin+orbit, 4096 injection controls (4096/0/674/674/0)
- Referee notes: Only excludes narrow fixed-direction constant-frequency hypothesis for the 3 selected peaks; free direction bound is 271 Hz which exceeds 218 Hz, so a different sky direction (e.g. RFI) is not excluded (README states this); assumes same feature in all scans and stable frequency axis; registered after peaks known; no alien claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
