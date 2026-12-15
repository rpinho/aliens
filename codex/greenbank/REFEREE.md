# Referee report: greenbank

**Verdict: PASS-WITH-NOTES**

- Question: Do two Green Bank pointings sharing a 1412.48393 MHz label (HIP 100064 = P24-02, HIP 54677 = P24-03) show off-target continuation or a steady-sky Doppler track?
- Headline: HIP 100064: strong on-target line, no convincing off-target continuation (score 2.29, 29/1120 controls ≥). HIP 54677: tempting off-target excess (3.81, 1/1120) that **failed** a pre-set holdout gate (2.06, 52/1120; pooled 3.96 is contaminated by selection). No fixed sky direction fits (worst error ≥52.76 Hz; direction length 4.25). "Do not promote either event."
- Numbers rerun: Partial. `replay.py` in a temp copy ran about 6 s: reproduced separation 129.85 d/12.284 d, cross-fit bound 52.759 Hz, norm 4.2498, predicted shifts −220.38/−213.39 Hz vs observed +46.31/+215.03 Hz. It then crashed on missing `hold_powers.npz` (validation step). `stacked.csv` matches the table: P24-02 widths 1/3/5/9 → 0.12/2.29/1.17/−0.01 with 29/1120; P24-03 3.81 with 1/1120.
- Referee notes: The holdout rows (hold_powers.npz) are not in the folder, so the 2.06 (52/1120), 0.30 final-scan and 3.96 numbers and the "failed replication" cannot be rechecked here (hold_headers/ranges only). The 129.85° pointing separation of the two sequences and the 18/18, 16/18 row-agreement counts were not rerun. Notes for the reader: scores are diagnostics, not significances; the width sensitivity (HIP 100064 is 2.29 at width 3 and ≈0 at 1 and 9 channels) shows fragility; the geometric exclusion is conditional on associating the three peaks with one tone and on the metadata. The PICKLES labelling explanation for the shared frequency is a hypothesis and the report says so. Wording is conservative.

## What was staged and excluded

Staged 36 files. Absolute local paths: none found; no scrubbing edits were needed.

Excluded (not published):

| file | bytes | SHA256 | reason |
|---|---|---|---|
| hold_powers.npz | 1607871 | ab3232b9d87e9b665d1866965f36525ab7af688781e95c2371d4c5740e5f2998 | npz/npy beyond the one allowed per study (rule: one array file up to 5 MB) |

SHA256SUMS: the lines for the excluded files above were removed so `shasum -c SHA256SUMS` passes on what is published.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `hold_powers.npz` | 1607871 | ab3232b9d87e9b665d1866965f36525ab7af688781e95c2371d4c5740e5f2998 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
