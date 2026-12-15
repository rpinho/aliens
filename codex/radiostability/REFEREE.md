# Referee record: radiostability

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Is there a second drifting signal beside MLc8?
- Headline: The two peaks stayed 248,240 Hz apart (±3 Hz) across three on-star scans, but not over the six earlier scans (278 Hz change). Common origin unknown.
- Numbers rerun: `mirror.py` fails with `ModuleNotFoundError: astropy`. `family.py` and `check.py` need `../mlc8`.
- Notes: `result.txt` matches the README: DC channel 520704 present in all 18 scans, a second candidate surviving at one channel, best lags 21 and 20. The 1725.5859375 MHz line is correctly identified as the instrument DC channel. The text states a reflected image is only an illustration.

## Staging note

The referee's room had no astropy, so these scripts stopped at import. Each one also reads a sibling study (mlc8 or painter99572's 15.9 MB `window.npz`) that is not in this bundle, so the replay could not run here even with astropy. The FAIL stands on that dependency, not on a numeric mismatch.

## Excluded from staging

- `.gitignore` (7 bytes, SHA256 `a7d8bdcefba82a95ebc021d87c629fdea21f13af953bf01e28b7cf8b0eeceb41`): housekeeping file.
- `band.npz` (5,786,651 bytes, SHA256 `f60acead57a6a7a5c9d1e162412432a40d8637982c9c1612b37f9d2792b00182`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Are there contemporaneous calibration-like lines near MLc8 that bound a common receiver frequency shift, and is there a companion drifting line?
- Headline: No stable reference line found (DC bin only, instrument artifact); companion near 1725.219 MHz stayed 248,240 Hz apart within 3 Hz over 3 on-star scans but varied by 278 Hz over six earlier scans; 32.22 Hz extra shift would be needed to close the horizon gap; reflected-window leakage score max 5.40
- Numbers rerun: Reran sh run.sh (portable mode: mirror.py, family.py vs mirror.txt/family.txt; under 1 s); no diffs; SHA256SUMS OK; full extract.py/check.py not rerun (needs original mlc8 cache plus uv/network deps)
- Referee notes: Exploratory/post-hoc search (FAMILY.md says trend seen first); README states no scores are false-alarm probabilities and 2 widths share data; minor: README says image fit 2.67 Hz while mirror.txt gives 2.66 Hz; calibration unconstrained so result is uncalibrated, no alien claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `band.npz` | 5786651 | f60acead57a6a7a5c9d1e162412432a40d8637982c9c1612b37f9d2792b00182 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Still excluded: `local/` (about 200 MB of extracted arrays, built by `extract.py` from the archive) stays out; `band.npz` is included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
