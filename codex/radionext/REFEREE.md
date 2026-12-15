# Referee record: radionext

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Does the revised nine-peak forecast predict twelve new scans (45–56)?
- Headline: No. Scores 1.19 and 0.37 against a threshold of 4. Offset search afterwards finds a nearby track a few channels lower (exploratory).
- Numbers rerun: `replay.sh` aborts (`../../../outputs/alien-life/mlc8/headers.json` missing).
- Notes: `first.txt` shows "primary 3 1.19371, 355 of 3010" and 420 reads, 613,860,712 B, matching the README. The post-hoc 5-channel pass is correctly called exploratory.

## Excluded from staging

- `window.npz` (10,614,464 bytes, SHA256 `78b7af3fcb7c585b8a7d9df291fa5d8a821d858250c29e6d4844b92016351add`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does a slope-corrected forecast line from earlier offsets predict a drifting line in new MLc8 scans 45-56?
- Headline: No: preregistered 3-channel test failed in both groups (scores 1.19 and 0.37 vs threshold 4; 355 and 1058 of 3010 shifts as high); post-hoc nearby smooth peak track not claimed as a source
- Numbers rerun: replay.sh (SHA256 check, forecast/evaluate/follow diffed vs scheduled/first/follow.txt) run in scratch with mlc8 sibling; all outputs identical; headline numbers (1.19/355, 0.37/1058, catalog changed 3+2=5 channels, 8192 injected) match
- Referee notes: Raw HDF5 not present (only window.npz cut; rebuild needs network) so archive step not checked; held-5ch pass on group 2 is exploratory and driven by scan 55 (stated in README); wording appropriately cautious

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `window.npz` | 10614464 | 78b7af3fcb7c585b8a7d9df291fa5d8a821d858250c29e6d4844b92016351add | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Still excluded: The `cache/` (about 627 MB) stays out; `window.npz` is included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
