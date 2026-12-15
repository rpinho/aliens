# Referee record: radiosky32

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Can Earth's motion explain the 32-scan frequency sequence as one steady tone?
- Headline: No. Every visible direction misses at least one peak by 45.42 Hz (19.87 Hz if the spectrum is inverted). Extrapolation to scans 45–57 also fails.
- Numbers rerun: `geometry.py` fails with `ModuleNotFoundError: astropy` (it imports `../radiohold/forecast.py`).
- Notes: `models.txt` matches the README table (45.418, 19.875, 139.752, 110.308, 19.542, 1.6149). `frozen.txt` shows 11,452 grid directions with 0 jointly within two bins. The "12 and 33 m/s" scale is declared only a scale. Wording is conditional on the model.

## Staging note

The referee's room had no astropy, so these scripts stopped at import. Each one also reads a sibling study (mlc8 or painter99572's 15.9 MB `window.npz`) that is not in this bundle, so the replay could not run here even with astropy. The FAIL stands on that dependency, not on a numeric mismatch.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can one steady distant fixed-direction signal moved only by Earth's motion explain the 32 chosen midpoint peaks (scans 26-57)?
- Headline: No: excluding scan 36 every visible direction misses a peak by at least 45.42 Hz (19.87 Hz with hypothetical spectral inversion) vs 5.67 Hz allowance; frozen radiohold grid extrapolation fails (70-189 Hz too high at scans 45-57)
- Numbers rerun: Reran sh replay.sh (geometry/models/frozen/envelope; about 20 s) in scratch with sibling folders; all four logs diffed identical; SHA256SUMS OK
- Referee notes: Retrospective test (PLAN says plan followed inspection of all 32 peaks); without horizon check the misfit is 19.54 Hz and relaxed polynomial diagnostics reach 5.47 Hz at degree 3 (stated as diagnostics only); peak association and calibration stability assumed; late arc 45-57 alone fits (1.61 Hz); README disclaims emitter identification and does not claim an inversion occurred; Doppler-scale m/s figures are conditional

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
