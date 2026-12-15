# Referee record: radioclock

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Can the 32 peak positions be one continuous drift?
- Headline: No: scan 36 breaks it (210 Hz off; two of 36 controls beat it). The median join discrepancy is 0.848 channels. Continuity is not established.
- Numbers rerun: `simulation.py` aborts. `window.npz` is absent and the path points outside the package (`../../../outputs/alien-life/mlc8`).
- Notes: `joins.txt` has the median 0.848, the max 83.8, 5 joins above 2 channels, and the permutation 1 of 4,096. The README is careful: the simulations show a large discrepancy does not prove a jump. The "phase concentration" item is correctly called not persuasive.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can the strongest nine-peak line across 32 Green Bank scans be one continuously drifting signal (local slopes vs frequency joins)?
- Headline: Local slopes are positive and mostly consistent with joins (median discrepancy 0.848 ch, 1 of 4096 slope permutations) but scan 36 breaks the sequence; cannot establish continuous emitter or celestial origin
- Numbers rerun: Reran replay.sh (simulation, joins, challenge scripts diffed against .txt; SHA256 OK; ~12 s) in scratch copy with sibling studies: all identical; spot-checked README numbers (0.848, 1/4096, 0.097, 0.501@64) against joins.txt
- Referee notes: Retrospective, window pre-selected on the peak; counterexamples (sinusoidal/doublet simulations exceed 2 ch in ~73-75% of pairs) are shown so the join test has weak specificity; slope-vs-finite-difference correlation only 0.097 overall; wording appropriately hedged, no alien claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
