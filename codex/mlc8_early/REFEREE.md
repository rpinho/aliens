# Referee record: mlc8_early

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL** (blind referee, batch 02)

* Question: Does a drifting line in six earlier Green Bank scans of other stars (HIP 47513/46367/46447/46454) predict MLc8's published frequency at the first HIP 62207 scan?
* Headline: Strongest line (+0.134 Hz/s, score 35.48 vs 10.84 next) predicts the MLc8 start frequency within 1.77 Hz (1 channel = 2.84 Hz); 12/16 integrations within 2 channels in scan 33; consistent with interference, no transmitter identified
* Numbers rerun: Scratch copy: controls.py ran (2048 injections, 0 wrong, 0 scramble, 0 wrong-grid crossings). search.py and audit.py cannot run: early.npz not shipped. Shipped results.json/audit.json read: top v=0.134, delta -1.768 Hz, score 35.48, next 10.84; raw peaks 67/96 within 2 bins (0,16,11,16,8,16); Theil-Sen +0.13794 Hz/s, +2.926 Hz; held-out 12/16 raw within 2 bins - all agree with README
* Referee notes: Not regenerated; consistency only. Even taken at face value the headline is softer than "within 1.77 Hz" suggests: the offset is -1.77/-3.02/-4.60 Hz for widths 3/1/5 channels, -6.78 Hz for median over scans, and +2.93 Hz for raw-peak fit (README discloses these); the published frequency and approximate drift range were known beforehand, the search band (+0.07 to +0.19 Hz/s) is built around it, and the nominal crossing epoch is "assumed from the scan name". The README itself says this is targeted, no full-search false-alarm probability, cannot exclude a second signal. The word "appeared" in the title should be read as "was found by a targeted search". Alien/transmitter claims: none (interference-consistent).
* FATAL item: mlc8_early** - early.npz missing; results.json/audit.json (35.48 vs 10.84, 67/96 raw peaks, 12/16 held-out) not regenerated.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `early.npz` (5,265,071 bytes): binary array over 5 MB. SHA256 531ec09d701d39ef70883c2adea593d287b8ce142b24009da90761a231c21a3a

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

Amendment 1 not applied: the headline rests on `early.npz` (5,265,071 bytes), just over the 5 MB limit.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does a drifting line recur in six earlier Green Bank scans of other stars (48-55 deg from HIP62207) at the published MLc8 frequency/drift?
- Headline: Strongest line (+0.134 Hz/s) predicts MLc8 frequency within 1.77 Hz at first HIP62207 scan; 12 of 16 rows within 2 channels; consistent with interference
- Numbers rerun: Reran controls.py/search.py/audit.py in scratch copy (~5 s): results.json and audit.json byte-identical; SHA256SUMS OK; scores 35.48/10.84, holdouts 20.60/27.71, 67/96 raw peaks, 12/16 held rows all match README
- Referee notes: Frequency/drift range known in advance (targeted recurrence; no significance); predicted offset depends on width (-1.77/-3.02/-4.60 Hz; median -6.78 Hz) so velocity is approximate; 3 of 6 scans saturate the clip; 4 of 16 held-out rows miss the prediction; 'scan 33 kept separate' but held-out comparison uses it; controls are synthetic white noise, not a false-alarm probability; wording appropriately attributes to interference not alien

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `early.npz` | 5265071 | 531ec09d701d39ef70883c2adea593d287b8ce142b24009da90761a231c21a3a | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
