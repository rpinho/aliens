# Referee record: radiopivot

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Does a sinusoidal turn in the HIP 99572 frequencies predict twelve more scans?
- Headline: No. The curve missed both groups (scores 0.24 and 0.29 against a threshold of 4). The source stays unknown.
- Numbers rerun: `model.py` fails with `ModuleNotFoundError: astropy`. It also needs `../painter99572/window.npz` (absent).
- Notes: `scoring.txt` matches the README (0.2442, 1,245 shifts, clock rank 240). Period and acceleration figures are called poorly constrained. The README says it is a null result.

## Staging note

The referee's room had no astropy, so these scripts stopped at import. Each one also reads a sibling study (mlc8 or painter99572's 15.9 MB `window.npz`) that is not in this bundle, so the replay could not run here even with astropy. The FAIL stands on that dependency, not on a numeric mismatch.

## Excluded from staging

- `window.npz` (21,207,401 bytes, SHA256 `e27b0c8bd09154376f260b2b754fdc6a6273c45951f5d0f5c48f86be04414809`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does a sinusoidal frequency curve fitted to three HIP 99572 peaks predict the line in 12 more Green Bank scans?
- Headline: No: predicted track failed in both groups (scores 0.24 and 0.29 vs >4 needed; 1245 and 1170 of 3010 shifts as strong); period poorly constrained; no source claim
- Numbers rerun: replay.sh (SHA check; model/verify/feasibility/scoring/stress/local diffed vs committed .txt) run in scratch with painter99572 sibling; rc=0 no diffs; scoring.txt shows 0.2442/1245/240 for first group; independent raw decoder not rerun (needs cache)
- Referee notes: Post-inspection checks (bandpass, local normalization) disclosed as post hoc; the 3-point sinusoid model is underdetermined (README says so); raw archive decode unverifiable here beyond packed window.npz; wording appropriately negative

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `window.npz` | 21207401 | e27b0c8bd09154376f260b2b754fdc6a6273c45951f5d0f5c48f86be04414809 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Still excluded: The `cache/` (about 664 MB) stays out; `window.npz` is included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
