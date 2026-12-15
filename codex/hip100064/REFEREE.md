# Referee report: hip100064

**Verdict: PASS-WITH-NOTES**

- Question: Do 30 held-out off-target rows around HIP 100064 (P24-02) continue the on-target line, using the fixed gate?
- Headline: Gate passed: joint score 3.46, 1/1120 shifted tracks ≥, all three pointings positive; fails at widths 1/5/9 (2.44/2.31/1.01); published slope misses by 17.12/38.22 Hz; image check matches all six panels (corr 0.509–0.530) after correcting the origin frequency. Source "unresolved", interference possible.
- Numbers rerun: Rerun in temp copy: controls (noise 1, planted 2048, scrambled 0, single 0; time controls OK); `analyze.py` gives drift misses 0/17.116/38.221 Hz, held 3.4577 with 1/1120, old 2.2856 with 29/1120, pooled 4.1332; `stress.py` gives 55/4096 circular-shift exceedances, reversed 0.197, drop-a-visit 3.32/2.65/2.50, far controls 31/11182, near 0/1368 with closest 3.44. All match the README. `compare.py` (image registration) could not run (`panels.npz` absent), so the 0.509–0.530 image correlations and the 1412.48539 vs 1412.48393 MHz origin reading are not rechecked.
- Referee notes: The bold headline says the test "passed", but the pass is marginal and fragile, as the report itself says: only the pre-planned 3-channel width passes; 55/4096 (1.3%) circular row shifts score as high (the gate allows ~1%); row time-shifts keep real power; controls are dependent and not a false-alarm probability; the held rows come from the same observation the earlier work could have used and the gate was designed after the earlier 18-row failure. This supersedes `greenbank`'s HIP 100064 "no continuation" statement, which used 18 rows only. Needs independent data. No claim of an artificial source is made.

## What was staged and excluded

Staged 29 files. Absolute local paths: none found; no scrubbing edits were needed.

Excluded (not published):

| file | bytes | SHA256 | reason |
|---|---|---|---|
| panels.npz | 49404 | 41872819cd677641fe78726c074ffcb499cd4252f1cd14e231d81c1c33b0e08c | npz/npy beyond the one allowed per study (rule: one array file up to 5 MB) |

SHA256SUMS: the lines for the excluded files above were removed so `shasum -c SHA256SUMS` passes on what is published.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `panels.npz` | 49404 | 41872819cd677641fe78726c074ffcb499cd4252f1cd14e231d81c1c33b0e08c | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
