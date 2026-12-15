# Referee record: radioother

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Does the HIP 100064 forecast hold on 18 more Green Bank scans?
- Headline: Group 1 passed, group 2 missed and group 3 missed clearly. Interference is plausible.
- Numbers rerun: `measure.py` aborts (`window.npz` absent).
- Notes: `result.txt` and `third.txt` match the README (4.149 / 7 shifts / rank 1; 1.032 / 451 / rank 297). The plan required both groups to pass. The README says the first plan's replication failed and does not claim persistence. It says the third test was fixed after seeing the first two outcomes.

## Excluded from staging

- `window.npz` (10,545,125 bytes, SHA256 `3f1cd60b4b42eea2463615e45e2b8bb931edcfc4d6ca4c1a904e3b3e14a8e7b9`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).
- `window3.npz` (5,273,911 bytes, SHA256 `5e23b2aac246777a1a50ff8a3c641f1ef5f625af3e674becc2000381f5912615`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz; removed line for excluded window3.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does the HIP 100064 line forecast (last two peaks extrapolated) persist in 18 additional Green Bank scans?
- Headline: Forecast passed group 9-14 (4.149) but missed 15-20 (3.815) and 21-26 (1.032); replication failed; interference plausible, no source claim
- Numbers rerun: replay.sh (SHA check; measure/stress/third diffed vs diagnostic/stress/third.txt) run in scratch; all identical; table values (4.14928/7/6/1; 3.8147/15/6/17; 1.03247/451/4/297) and pooled 5.5062 found in logs; independent LZ4 raw decode steps and fetch not rerun (need HDF5 cache/network)
- Referee notes: Third-group test was fixed after seeing first two outcomes (disclosed); group-1 pass is fragile (1-channel shift or baseline removal drops it below 4); raw-archive verification not checkable here beyond packed window npz files; wording appropriately negative

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `window.npz` | 10545125 | 3f1cd60b4b42eea2463615e45e2b8bb931edcfc4d6ca4c1a904e3b3e14a8e7b9 | bundle |
| `window3.npz` | 5273911 | 5e23b2aac246777a1a50ff8a3c641f1ef5f625af3e674becc2000381f5912615 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 2 lines); each was checked against the file.

Still excluded: The `cache/` (about 927 MB) stays out; `window.npz` and `window3.npz` are included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
