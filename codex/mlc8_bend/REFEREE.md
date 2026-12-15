# Referee record: mlc8_bend

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL** (blind referee, batch 02)

* Question: Where does the three-peak quadratic (curved) forecast for MLc8 lose the signal in the six later scans?
* Headline: Quadratic through 3 HIP 62207 peaks scores 7.45 on later scans (first three 9.05, last three 0.77); result depends on rounding and the sharp time split, so inconclusive about a single drifting source
* Numbers rerun: test.py cannot run: it reads ../mlc8/window.npz, which is not shipped (even with sibling mlc8 copied). results.txt read: 7.4503, 9.0468, 0.7672 (660/3010), drop scores 4.41-8.13, ties 3/720 and 21/4096, integer 9/27, fractional 3008 & 1493 of 4096, synthetic 2048/1172/32/0/0 - all agree with README wording
* Referee notes: Nothing regenerated. Wording is appropriately cautious (diagnostic, post hoc rounding tests, no Gaussian significance, "inconclusive"), and README matches results.txt, so a reader with the original window.npz would probably confirm - but that is not testable here. Evidence level: consistency only.
* FATAL item: mlc8_bend** - test.py reads ../mlc8/window.npz (missing); nothing regenerated.

## Staging

Nothing was excluded.

Amendment 1 not applied: `test.py` needs `../mlc8/window.npz` (15,800,955 bytes), over the 5 MB limit.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Why does a diagnostic quadratic through three training peaks score 7.45 on six later scans, and is that robust?
- Headline: Score 7.45 driven by first half (9.05 vs 0.77 for last three; 660/3010 shifts) and sensitive to rounding (9/27 integer perturbations, 1493/4096 half-channel); inconclusive
- Numbers rerun: reran test.py against sibling mlc8 in scratch: all numbers in results.txt matched (7.4503, 9.0468, 0.7672, drop scores, 3/21, 9/27, 3008/1493, 2048/1172/32/0/0)
- Referee notes: candidly states post hoc additions and that it cannot estimate false alarms; no SHA256SUMS in folder

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
