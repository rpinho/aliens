# Referee record: radioref

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Could a fixed sky direction produce the observed frequency changes?
- Headline: No fixed direction above Green Bank's horizon fits; the best is 8.64° below it. A receiver-frame linear ramp fits within 2.72 Hz.
- Numbers rerun: `test.py` fails with `ModuleNotFoundError: astropy`. It also needs `../mlc8/window.npz`.
- Notes: `result.txt` matches the README: 186.1054 Hz visible bound, 92.15° joint angle, −8.6434° elevation, 2.7122 Hz receiver-ramp residual. The conclusion is conditional on a steady tone, a fixed direction and stable receiver calibration.

## Staging note

The referee's room had no astropy, so these scripts stopped at import. Each one also reads a sibling study (mlc8 or painter99572's 15.9 MB `window.npz`) that is not in this bundle, so the replay could not run here even with astropy. The FAIL stands on that dependency, not on a numeric mismatch.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can a steady distant fixed-direction tone, shifted only by Earth's motion, produce the three HIP 62207 peak frequency changes (110.58 and 218.33 Hz over 750 and 1518 s)?
- Headline: Every fixed direction fitting both changes (2-channel tolerance) is below the Green Bank horizon (highest 8.64 deg below; closest 92.15 deg from pointing); visible-sky max rise 186.11 Hz vs 218.33 observed
- Numbers rerun: Reran test.py in scratch copy with ../mlc8 (about 1 min); output identical to result.txt; SHA256SUMS OK
- Referee notes: Conclusion holds only under stated assumptions (stable receiver calibration, fixed distant source, recorded channel sign); radiostability shows a 32.22 Hz linear receiver offset would close the gap, so this is model exclusion not evidence of anything; README states this; synthetic controls test formulas only; needs sibling mlc8 data

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
