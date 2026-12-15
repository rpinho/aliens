# Referee record: radionull

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Do scans 45–56 follow the forecast from 41–44?
- Headline: Forecast missed (rank 620/3,501, mean 0.5196). A pre-planned offset search finds a track that agrees across two halves (rank 1 of 107, 0.8742).
- Numbers rerun: `test.py` aborts (`../../radionext/cache/72367.json` missing).
- Notes: `test.txt` matches the README (0.519551, rank 620, 0.857271/0.891202, mean 0.874237, gain 0.354686). `attack.txt` has 0 "as good" for the random fixed trend. The exchangeability bounds (3/3,501 and 1/107) are stated as conditional only. The README says the two halves overlap in time, so the offset result tests interpolation, not extrapolation.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Is the extrapolated drift forecast on scans 45-56 distinguishable from null translations/permutations, and does a nearby adjusted track exist?
- Headline: Forecast failed (rank 620/3501, 0.5196); post-search adjusted track cross-fitted odd/even scores 0.857/0.891 (first of 107 intervals) - a reproducible pattern in these data, no source claim
- Numbers rerun: replay.sh (SHA check; rank/test/attack diffed vs preflight/test/attack.txt) run in scratch alongside radionext; all identical (19 s)
- Referee notes: The adjusted-path result is a post-hoc search on the same observation session; cross-fit halves interleave in time so they test interpolation not extrapolation (README says so); 'reproducible pattern' wording should not be read as independent confirmation; bounds are conditional on exchangeability which README concedes

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
