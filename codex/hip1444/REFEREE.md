# Referee report: hip1444

**Verdict: PASS-WITH-NOTES**

- Question: Does HIP 1444 (Painter+24 Fig. 21, 1412.48555 MHz) show a steady drifting line across its three on-target scans, and does it relate to HIP 100064/54677?
- Headline: No. Three peaks move the same way but at changing rates (−0.13/−0.10/−0.02 Hz/s); a straight line misses the middle visit by 15.18 Hz (tolerance 5.67); the printed −0.071 Hz/s is off by 36.13 and 26.76 Hz; no off-target trajectory tested. Earlier-star frequencies: best score 2.19, 18/782. "Neither check establishes a common signal."
- Numbers rerun: Partial. In a temp copy with siblings, `tests.py` controls ran: [null 0, planted 2048, scrambled 0, exact bin 2048, rate accuracy 2048]; random-triple linear passes 11 (matches "eleven of 2,048"); OFF/distant-shift controls passed. `pixels.py`, `analyze.py` and `cross.py` need `window.npz`, which is absent, so the peak positions and the straight-line failure were not regenerated. From committed files: `result.json` peak error 15.181 Hz (1 bin) and 16.125 (3 bins), pass_all=false; `peaks.csv` printed-law errors 36.13/26.76 and drifts −0.13/−0.10/−0.02; `aperture.csv` max score 2.1941 with 18/782 (all match the README).
- Referee notes: The claim is a failed-test claim, conservatively worded. Notes: the raw window the peaks come from is not shipped, so peak extraction cannot be rechecked. The one-bin peak was often a brighter unrelated line (one other block stronger in every scan), so the "tracks" are line-of-sight peak picks. The image-grid failure at the 512-bin reference is documented. The 11/2048 random-triple pass rate shows that the straight-line criterion is not very strict.

## What was staged and excluded

Staged 27 files. Absolute local paths: none found; no scrubbing edits were needed.

Excluded (not published):

| file | bytes | SHA256 | reason |
|---|---|---|---|
| window.npz | 15819992 | 3b41a670801c6617ffedff428dda1925ce03632088e626442acc9694474758ac | npz/npy beyond the one allowed per study (rule: one array file up to 5 MB) |

SHA256SUMS: the lines for the excluded files above were removed so `shasum -c SHA256SUMS` passes on what is published.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `window.npz` | 15819992 | 3b41a670801c6617ffedff428dda1925ce03632088e626442acc9694474758ac | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
