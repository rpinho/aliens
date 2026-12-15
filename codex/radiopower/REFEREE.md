# Referee record: radiopower

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Did the nine-peak line fail on scans 41–44, and what does the data show instead?
- Headline: The straight-line forecast scored −0.30. The strongest peaks sit 5/10/14/18 channels lower. This pattern was noticed after the fact and is not evidence of a source.
- Numbers rerun: `replay.sh` aborts (`../mlc8` not found).
- Notes: `offset.txt` has the reversed-trend sum 43.623 and the leave-one-out sum 197.637, both matching the README. The sensitivity table is in `sweep.csv`. The text clearly flags the offsets as exploratory.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Would a signal like that seen in scans 39-40 be detectable on the straight-line forecast in scans 41-44, and where is the power instead?
- Headline: Forecast scored -0.30 though injected full-strength copies pass (3010/3010); strongest nearby peaks are +5/+10/+14/+18 channels away (post hoc, drift 0.10644 Hz/s); no source claim
- Numbers rerun: replay.sh (SHA check; audit/checks/offset and sweep.csv diffed vs committed) run in scratch with mlc8 sibling; rc=0 no diffs; loo sum 197.637 and reverse-trend 43.623 confirmed in offset.txt
- Referee notes: Offset track is an explicitly post-hoc search on the same four scans (README says a new interval is needed); reverse-trend control scoring 43.6 above all 46 intervals shows the rank statistic is weakly discriminating; wording appropriately cautious

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
