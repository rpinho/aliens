# Referee record: mlc8

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL** (blind referee, batch 02)

* Question: Is Breakthrough Listen/Green Bank candidate MLc8 (HIP 62207 on-target) a drifting narrowband line that persists across 18 scans, or interference?
* Headline: Predicted drifting line appears in all 3 comparison scans (score 6.00, 0/3010 shifts) but fails the six later scans (1.02, 462/3010); supports earlier interference classification; emitter unidentified
* Numbers rerun: Scratch copy: tests.py, calibration.py, interim.py, challenge.py run and give 2048/2048 planted, 0 null/scrambled passes, interim 3-scan score 6.306 (n=498) with leave-one-out 4.9/5.5/4.2 (n=498); shipped robustness.json leave-one-out 4.419/4.906/5.463 matches README 4.42-5.46; shipped tests.csv has linear off 5.99996, late 1.015 (462/3010) matching table
* Referee notes: analyze.py, aux.py, robustness.py need window.npz which is not shipped, so the headline 3,010-shift table (68.78/6.00/1.02), the 4,096 time-shuffle count and robustness.json were NOT regenerated - verified only for self-consistency with tests.csv. `verify.sh` therefore fails at aux.py. Two off-star scores appear (6.00 at n=3010 vs 6.31 at n=498 in ROBUST.md/mlc3 README); both are legitimate but different search sizes. Score is explicitly not a Gaussian significance. Sibling links (../mlc8_gate, ../mlc8_late, ../mlc8_curve, ../mlc8_bend) are covered separately. Conclusion (interference-consistent, no source identified) is not overstated; "early power dominated by one scan" is disclosed.
* FATAL item: mlc8_check** - the raw decode audit cannot be repeated without the original mlc8 cache and sparse HDF5 byte ranges; only the receipts can be read.
* FATAL item: mlc8** - window.npz (needed by analyze.py, aux.py, robustness.py) is missing, so the headline table (68.78 / 6.00 / 1.02 with 0/0/462 of 3,010) and robustness.json are not regenerated; `verify.sh` fails at aux.py.
* FATAL item: mlc8_bend** - test.py reads ../mlc8/window.npz (missing); nothing regenerated.
* FATAL item: mlc8_late** - ../mlc8/window.npz missing; the 18-scan late scores (2.59/19, 1.02/462) not regenerated (control simulations do reproduce).

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `window.npz` (15,800,955 bytes): binary array over 5 MB. SHA256 6da43ae80b68cce189f08057070c1af339a7727333e969c727469400e85b9fd9

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

Amendment 1 not applied: the headline rests on `window.npz` (15,800,955 bytes), over the 5 MB limit.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does a straight drift line fitted to three HIP 62207 scans of MLc8 (4 Jun 2016) predict signal in intervening, earlier and later scans?
- Headline: Present in 3 intervening scans (score 6.00, 0/3010 shifts), fails in six later (1.02, 462/3010); supports prior interference classification, emitter unidentified
- Numbers rerun: reran verify.sh in scratch copy (7.5 s): all tests.csv numbers matched (68.78/6.00/1.02, drift 0.14382, resid 1.81 Hz, calibration 2048/2048, scan-deleted 4.42-5.46), SHA256SUMS OK
- Referee notes: early score 68.78 dominated by one scan (141); single-channel score 3.37 missed threshold (disclosed); intervening scans are interpolation so on/off agreement is consistent with RFI not a source claim; raw downloads not in folder (replay starts from extracts)

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `window.npz` | 15800955 | 6da43ae80b68cce189f08057070c1af339a7727333e969c727469400e85b9fd9 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Still excluded: The reduced-spectrum `cache/` (about 923 MB) and the public `top_8_data.pkl` (12.6 MB, read only by the extraction step) stay out; `window.npz` holds the extracted window.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
