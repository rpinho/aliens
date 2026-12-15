# Referee report: imaging

**Verdict: PASS-WITH-NOTES**

- Question: Do Legacy Survey DR9/DR10 images show a blended extended neighbour for the three DESI candidate positions (8378.4, 8012, 7847.2 Å)?
- Headline: 8378 has the clearest imaging counterpart: a faint extended object 1.25″ N (+0.184″ E) of the Gaia source; light centroid shifts 0.097″ g→z and 0/48 isolated controls shift as far (0.85″ weighting). 8012: 0.025″ (23/48 ≥), ordinary. 7847: 0.077″ (45/48 ≥), unreliable (bright-star halo), photo-z favours [O II]. "Imaging cannot say which object emitted the line."
- Numbers rerun: Partial rerun. In a temp copy with `stamps9.npz` missing, I limited `audit.py` to DR10 (loop `[10,9]`→`[10]`) and ran `replay.py` (about 1 s). DR10 rows of `centroids.csv`, `contrast.csv`, `morphology.csv`, `offsets.csv` and `injections.csv` are **identical** to the shipped files. Printed: 8378 offset 0.09717″, n_ge 0/48; 8012 0.02536″, 23/48; 7847 0.07738″, 45/48; 8378 neighbour-incidence 3 extended and 0 compatible of 203 at 1.264″ (5/203 at 3″); 8012 3/79 within 2.745″. All match the report. DR9 results (the "DR9 gives 0.094″" claim) could not be rerun.
- Referee notes: The wording is appropriately hedged (post hoc selection, "descriptive" exceedances, "local incidence rates, not false-alarm probabilities"). Notes: the 8378 shift is aperture dependent (control exceedances 1, 0, 6 of 48 at 0.55″, 0.85″, 1.4″ weighting), and the catalog model itself predicts 0.065″, so the measured 0.097″ is only modestly above what the catalog would give; DR9 and DR10 share exposures and are not independent; photo-z of the neighbour (median 0.626, 68% 0.554–0.685; 0.508 without i) only loosely matches z=0.673; the small-radius (1.264″) search radius came from the observed pair. `fibercheck` found the fibre-flux behaviour does not favour the neighbour (≈2σ opposite). No claim of artificial origin.

## What was staged and excluded

Staged 34 files. Absolute local paths: none found; no scrubbing edits were needed.

Excluded (not published):

| file | bytes | SHA256 | reason |
|---|---|---|---|
| stamps9.npz | 3927584 | 34d777ab6e3d0d3237fd5bcd30df43ea83df6981a11263c64bc14955ed0d8808 | npz/npy beyond the one allowed per study (rule: one array file up to 5 MB) |

SHA256SUMS: the lines for the excluded files above were removed so `shasum -c SHA256SUMS` passes on what is published.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `stamps9.npz` | 3927584 | 34d777ab6e3d0d3237fd5bcd30df43ea83df6981a11263c64bc14955ed0d8808 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
