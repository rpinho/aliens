# Referee record: lifelco5

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Do public LCO June 2023 frames of Tabby's Star test the fifth proposed period window (1367.3-1368.3 d)?
* Headline: June 2 apparent blue dimming is a brightness/background-dependent calibration artefact (sign flips after matching); data neither establish a repeat nor exclude the interval; no artificial-origin claim
* Numbers rerun: On a scratch copy: schedule.py, survey.py, checkbias.py (bias.csv, bias_summary.csv), pool.py (pooled.csv) all reproduce byte-identical. Spot checks: evening B fixed/Kron 0.0213/0.0223 -> 2.11%/2.21% fade; i' 0.81/0.86%; Kron B fit -0.27%, nearest -1.00%; i' +0.71%/+0.52%; recovery 7/15 fixed (frame)
* Referee notes: Raw frames (3.4 GB, ../data) absent, so pack.py extraction and frame hash checks could not be rerun; inject.py/stress.py/surface.py/checks.py not rerun (time/low priority). "3 of 27 controls exceed target" and Spearman -0.803/-0.824 and 32,768 permutations not independently checked. Reductions disagree in sign/size (acknowledged in README). Cause attributed to low-background nonlinearity is explicitly unconfirmed for camera kb24. Several analyses are post hoc and flagged as such. Wording is conservative and appropriately says the null cannot exclude the window.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `loo.npz` (5,517 bytes): second binary array (one .npz/.npy per study). SHA256 10aa7c5345ead37acce65cde70328adf7687f8279bca6b10020893d2bbe17015
* `sensitivity.csv` (1,776,545 bytes): over 500 KB. SHA256 ce7f14cf2f56da8707261dd34835cd4517cf84ccb6beea47919710baff8c1ed1

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `loo.npz` | 5517 | 10aa7c5345ead37acce65cde70328adf7687f8279bca6b10020893d2bbe17015 | bundle |
| `sensitivity.csv` | 1776545 | ce7f14cf2f56da8707261dd34835cd4517cf84ccb6beea47919710baff8c1ed1 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 2 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
