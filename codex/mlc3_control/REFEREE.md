# Referee record: mlc3_control

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL** (blind referee, batch 02)

* Question: Did a 5:2 frequency relation between Green Bank peak tracks MLc3 and MLc8 predict the six later MLc8 scans?
* Headline: No: 5:2 forecast scored 0.604 (<4 threshold; 822/3010 shifts as strong); relation is consistent with drifting interference; no transmitter identified
* Numbers rerun: Correction on re-read: the late-scan scores (0.604, 2.591, 1.015, 822/3010, 419/720) come from late.json / late_check.txt, which depend on ../mlc8_curve/late.npz and were only READ, not regenerated. Scratch copy: control.py (2048/0/3/0), ratio.py->ratio.txt, forecast.py->forecast.json, crosscheck.py (scores 62.647/4.3116/79.630/10.674 agree to 1e-13), integrity.py->locations.json, window_overlap.py->overlap.txt all identical. Read from outputs: early slope 0.05386, off score 4.31, target slope 0.05791 score 10.67, cross score 0.604 (median miss 23.0), early-MLc8 2.591 (5.37), observed late errors 6.5 to 335 bins
* Referee notes: validation.py (needs original cache arg), off.py (needs companion.npz), and adjacent.py/late.sh (need ../mlc8_curve/late.npz and the 18-scan cache) could NOT be run: the late-scan result (late.json, 3,010/720 rank counts, 2,048 planted tests with 11/2048 noise passes, 592/2048 shuffle passes) was cross-read only. `verify.sh` as shipped exits at the last step because ../mlc8_curve/late.npz is absent. Links to ../ratio_null, ../mlc8_late, and GitHub objects are outside the folder/unreachable. README is internally careful (exploratory, post hoc 5:2 idea, thresholds do not establish common cause); the "2.49905" slope and 2.475-2.519 interval were not individually re-derived. Conclusion is negative, so wording does not overreach.
* FATAL item: mlc3_control** - late.json/late_check.txt depend on ../mlc8_curve/late.npz (missing); 0.604 and the 822/3010 rank counts not regenerated (early-track parts, ratio, forecast, crosscheck do reproduce); verify.sh exits at its last step.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `companion.npz` (1,317,435 bytes): second binary array (one .npz/.npy per study). SHA256 5c17c0f2bc0fb6e29fc62be6d0b1af5121918a564f45f5bd848cffc884e03d2d

Checksum lists edited: the lines for the excluded files above were removed from `LATE_SHA256SUMS`; all other lines are unchanged.

Amendment 1 not applied: the late-scan headline needs `../mlc8_curve/late.npz` (5,267,706 bytes), just over the 5 MB limit, and that file belongs to another study.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does a 5:2 frequency relation between MLc3 and MLc8 (spotted in early scans) predict the six later MLc8 spectra?
- Headline: It does not (fixed 5:2 score 0.604, 822/3010 shifts as strong); both tracks consistent with drifting interference; no transmitter identified
- Numbers rerun: reran verify.sh in scratch copy with ../mlc8_curve: control/ratio/forecast outputs cmp-identical (e.g. early OFF 4.3116; target OFF 10.674), all SHA256SUMS and LATE_SHA256SUMS OK
- Referee notes: negative/null result worded cautiously; all tests post hoc/exploratory and share data with mlc8 siblings; 'Git object hash' check of historical JSON and Ma pkl extraction not re-checkable offline; late.sh full replay from original cache not run (adjacent path used)

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `companion.npz` | 1317435 | 5c17c0f2bc0fb6e29fc62be6d0b1af5121918a564f45f5bd848cffc884e03d2d | bundle |

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
