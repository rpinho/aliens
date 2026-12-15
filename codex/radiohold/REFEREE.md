# Referee record: radiohold

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Does the inverted-frequency model predict power in scans 34–44?
- Headline: Best fit finds below-median power in all six later scans. A straight line catches scans 39–40 and then loses them. No inversion is established.
- Numbers rerun: `forecast.py` fails with `ModuleNotFoundError: astropy`. It also needs `../mlc8`.
- Notes: `results.txt` and `census.txt` match the README (5.95/2.57/…, 11,452 / 10,822 / 204 / 31). The README itself calls the test retrospective and the counts descriptive.

## Staging note

The referee's room had no astropy, so these scripts stopped at import. Each one also reads a sibling study (mlc8 or painter99572's 15.9 MB `window.npz`) that is not in this bundle, so the replay could not run here even with astropy. The FAIL stands on that dependency, not on a numeric mismatch.

## Excluded from staging

- `.gitignore` (24 bytes, SHA256 `696c432cfdcbf3b20142c1603315d5ab474bb188ed7c34a6c2c76de4a66e60e1`): housekeeping file.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does a frozen reflected-frequency (inversion) model fitted to nine peaks predict power in later scans 39-44?
- Headline: Best-fit inversion model lands below-median power in all six later scans (score -1.75) while a straight line scores 4.70 then loses it (scans 39-40 only); neither identifies a source
- Numbers rerun: Reran replay.sh (forecast.py, test.py, stress.py diffed against txt; SHA256 OK; 17 s) in scratch copy with mlc8/allsky/radionext: identical; FULL=1 census not rerun (time) but checksums OK
- Referee notes: Retrospective (prior mlc8/allsky results known); table values (5.95/-1.75, 5.88/-0.93, 2.57/4.70) match forecast/test outputs; 39 of 720 permutations beat the line and removing scans 39-40 drops it to -0.30; many post-hoc counts disclosed; negative result, no alien claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Still excluded: `tracks.npy` (26.4 MB) stays out; `replay.sh` regenerates it.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
