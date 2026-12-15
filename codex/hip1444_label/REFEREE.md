# Referee report: hip1444_label

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

- Question: Does the HIP 1444 Figure 21 image match the archived scans if the plot centre is taken as the literal printed label (not the 512-bin grid centre)?
- Headline: Yes at the literal label (−58 channels from the grid point): correct-scan correlation 0.576–0.605 (linear), 0.802–0.817 (overlap-average); every best match is the correct scan; the grid point and both displaced centres (0, ±512) fail. Provenance only.
- Numbers rerun: None. `register.py` loads `../hip1444/window.npz`, absent; `panels.npz` was shipped. From committed `registration.json` I recomputed: −58 linear diag min/max 0.576/0.605, mean 0.802/0.817, passed=true; 0, ±512 centres have diag
- Referee notes: r

## Why it failed

The scripts need input files that are not in this study's bundle (see notes above). The study's own result tables agree with its write-up where the referee could check them by hand; the failure is about reproducibility from the published files, not about wording. Amendment 1 did not apply: the missing inputs live in another study's folder and/or exceed the 5 MB single-file limit.

## What was staged and excluded

Staged 6 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does the 1412.48555 MHz label on the Fig 21 HIP 1444 panels match the archive spectra at the literal label position (58 channels from the 512-grid centre)?
- Headline: Only the literal-label position matched all six scans (linear corr 0.576-0.605; fractional-overlap 0.802-0.817; all strongest matches on correct scan); grid centre and +/-512 shifts fail
- Numbers rerun: Reran verify.sh with ../hip1444 (window.npz/panels.npz/match.json): synthetic controls 2048/0/0/0 both modes, all printed correlations and passed flags identical to README and registration.json; SHA OK
- Referee notes: Image-registration check only; moderate correlations (0.58-0.82); same pipeline and assumptions across six scans; no frequency or slope search; no signal/alien inference

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
