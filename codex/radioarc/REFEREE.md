# Referee record: radioarc

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Does the revised track predict power in scans 26 and 57, 47° and 30° from HIP 62207?
- Headline: Scan 57 gets excess at the revised prediction (15/16 rows; 0/3,010 translated windows as strong). Scan 26, at the original prediction, scores 4.79 (14/16; 102/4,096 row permutations as strong). This favors interference.
- Numbers rerun: `check.py` aborts (`window.npz` absent; `../mlc8` and `../radionext/cache` missing).
- Notes: `results.txt` matches the README: early 4.7895, 14 rows, 102 permutations; late 11.075, 15 rows; 190.33 min; separations 47.09° and 29.71°. The text correctly says the earlier 12-scan forecast failed and that this is one lucky-looking later success. The shifted-window counts are not false-alarm probabilities.

## Staging note

`window.npz` is staged here; the replay fails because it imports code and headers from the sibling studies radionext and mlc8, which are not in this study's bundle.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does a revised drift forecast (+5 channel adjustment) predict excess power in the next Green Bank scan (57, HIP68634, 29.7 deg off) and the original forecast in scan 26?
- Headline: Scan 57: score 11.07, 15/16 rows above median, 0 of 3010 windows as strong; scan 26 earlier point 4.79 with 14/16 rows; interpreted as supporting interference, not source identification
- Numbers rerun: Reran replay.sh (SHA256 + check.py diff vs results.txt, with sibling mlc8/radionext/allsky copied) in scratch: identical output
- Referee notes: Offset +5 was chosen after the earlier 12-scan forecast failed (disclosed, README says that failure stands); scan 26 less specific (102 of 4096 row permutations as high); zero-offset control scores 2.86 (fails) and linear fails so the pass depends on the adjustment/curve model; injection test is synthetic; only the relevant band (70 byte ranges) is present so nothing re-fetchable

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
