# Referee record: mlc8_curve

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL** (blind referee, batch 02)

* Question: Can a changing drift rate (quadratic / joint-line forecasts) rescue the MLc8 prediction for the six later scans?
* Headline: None of three locked forecasts passed: joint quadratic 49/96 rows above median, joint line 62/96 but 4/6 scans positive and 29/720 permutations (plan needed 64 rows, 5 scans, <=3); target-only also missed
* Numbers rerun: Scratch copy: forecast.py regenerates forecast.json byte-identically (joint2 coeffs -0.6766, -49.238, -0.5663); evaluate.py/rows.py control counts reproduce README (planted 2048, row+scan alone admitted 124 scrambled, both-gates 6 scrambled, 0 noise, 0 shifted). Shipped late.csv (hash OK) shows 49 / 62 positive rows, 4 positive scans, 29 scan-permutations - matches README
* Referee notes: late.py needs late.npz (not shipped; replay.sh silently skips it), so late.csv, i.e. the headline numbers, were not regenerated. Read-through shows the README is accurate to late.csv and negative in tone; a reader with late.npz would likely confirm. The three forecasts share observations with mlc8/mlc8_bend (README says so). No claim of a transmitter. Note: replay.sh "passes" without ever testing the late result because the skip is silent.
* FATAL item: mlc8_curve** - late.npz missing; late.csv (49/96, 62/96 rows, 29/720 permutations) not regenerated, and replay.sh skips that step silently, so it reports success without testing the result.
* FATAL item: mlc3_control** - late.json/late_check.txt depend on ../mlc8_curve/late.npz (missing); 0.604 and the 822/3010 rank counts not regenerated (early-track parts, ratio, forecast, crosscheck do reproduce); verify.sh exits at its last step.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `late.npz` (5,267,706 bytes): binary array over 5 MB. SHA256 77e1fa47c3a0c01604e6df38335ac3b9269d09ceb45e634453585315ceb7733f

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

Amendment 1 not applied: the headline rests on `late.npz` (5,267,706 bytes), just over the 5 MB limit.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can a constant-acceleration (quadratic) or joint-line drift model rescue the MLc8 forecast for six later scans?
- Headline: No: none of three locked forecasts passed all criteria (joint line 62/96 rows, 4/6 scans, 29/720 permutations vs required 64/5/<=3; quadratic 49/96)
- Numbers rerun: reran replay.sh in scratch copy: forecast.json, late.csv numbers (all nine rows incl. joint1 w3 0.5036/62/4/0/6/29) and calibration counts matched; SHA256SUMS OK
- Referee notes: negative result; shares observations with mlc8/mlc8_bend; simulation counts reduced-set caveat disclosed; near-pass of joint1 is stated plainly as failing the preset plan

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `late.npz` | 5267706 | 77e1fa47c3a0c01604e6df38335ac3b9269d09ceb45e634453585315ceb7733f | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
