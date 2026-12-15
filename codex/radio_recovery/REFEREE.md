# Referee record: radio_recovery

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Can eight unscored Green Bank rows (G21-01…07, F22-04) be read from raw SIGPROC files?
- Headline: Yes, real spectra exist at the stated frequencies. This recovers data access only. No verdicts change.
- Numbers rerun: Ran the offset controls and the inventory step ("Eligible cases 22, headers 442, success 386"). `replay.py` then aborts: `windows.npz` is absent.
- Notes: `reads.json` is consistent with the README: 50 windows × 16 rows = 800 ranges × 16,388 B = 13,110,400 B. The "finite, positive, variable power" claim is about the raw windows, which are not shipped. The wording is modest and makes no claim about signals.

## Excluded from staging

- `windows.npz` (11,081,449 bytes, SHA256 `9303cd04a13d9d20ab09112dc2ab211178f73e933dadd4750b62e3a7e90122ac`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can eight formerly unscored UNEXPLAINED rows (7 Gajjar GC C-band G21-01..07 and F22-04) be scored from raw Green Bank SIGPROC data missed by the HDF5-only selector?
- Headline: Real spectra recovered (50 windows x 16 rows x 4097 ch, 26 files); data-access recovery only, no verdict revised, no source claim
- Numbers rerun: Reran verify.sh (replay.py: offset controls, 442 headers/386 readable, 800 range SHA256 = 13,110,400 bytes verified; all SHA256SUMS OK) in scratch copy: matched
- Referee notes: Range reads cannot be re-verified against source (no network) so only archived windows.npz checked; F22-04 is a candidate match only (no exact event time); G21 timing match to Gajjar Fig 7 relies on header starts within 0.5 s; P20-09/P24-06 extra sequences are dates not confirmed six-scan cadences; correctly makes no astrophysical claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `windows.npz` | 11081449 | 9303cd04a13d9d20ab09112dc2ab211178f73e933dadd4750b62e3a7e90122ac | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Still excluded: The per-record `cache/` (about 33 MB, many files) stays out; `windows.npz` holds the combined windows.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
