# Referee record: lifeh2

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does Sky Patrol (ASAS-SN V3) g photometry test the ≥0.809 mag / 26.09 h brightening predicted by the ir_simultaneous dust model?
* Headline: The two critical instants fall in a 12.16-day gap with no usable g data; no direct test is possible; in 620 field/camera pairs 18–34 h apart no change reached 0.23 mag
* Numbers rerun: No script runs (needs `../private/patrol.csv` and `pass/*.xml`). Recomputed the 12.156 d gap, flanking medians 14.447/14.512, 2/53 instants within 2.5 h (2.11 h, 1.08 h) from near.csv/timing.csv. All duty.csv, filters.csv, joint.csv and trials.csv values match the README
* Referee notes: The 0.809 mag prediction exists only at tolerance 1.25. At 1.30 it is −0.03 mag (no brightening needed). The duty-cycle "recovery" injects the signal into differences and only checks arithmetic (stated). Not a population limit

## Referee detail

- **Question:** the earlier ir_simultaneous model (blackbody × Gordon dust, rate-limited) predicts ≥0.809 mag of synthetic PS1 g brightening between MJD 61069.66 and 61070.75. Did ASAS-SN observe it?
- **Checks:** near.csv gives a gap of 12.156 d around the critical instants, with flanking visit medians 14.447 (bH) and 14.512 (bD) in different cameras. timing.csv has n25 > 0 for exactly two of 53 instants (−2.11 h, +1.08 h) and n05 = 0 everywhere. filters.csv: aperture g at 1.25 = 0.8090, SDSS 0.832, ZTF 0.821; ePSF 0.505/0.521/0.513; at 1.30 all are negative. duty.csv: 620 pairs, 211 disjoint, max brightening 0.1377, max fade 0.2226; 53/23 at ±0.5 h; 733 pairs and 0.195 with the looser mask. joint.csv 0.19569 / 35 shapes, ePSF 0.17954 / 69. trials.csv 8139/8192 and 3/93. Everything matches.
- **Code reading:** duty.py groups visits within 30 min per camera/field and pairs each with the nearest visit 18–34 h later. Sign: positive = later brighter. The "half_recovery" adds the 0.809 signal to resampled differences, so it is an arithmetic check only, as the README says.
- **Caveats for readers:** the prediction is entirely conditional on tolerance 1.25 and disappears at 1.30. Sky Patrol has no data at the instants. The field-pair statistics describe typical day-scale changes and do not bound rare events. The conclusion is "untestable here", and that is how it is worded.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `long_field.csv`: over 500 KB 2812400 a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d
- `pass/SDSS.g.xml`: type excluded (.xml) 14873 ea4dc3871f0c5dcd9ef276fcebe5e9bca6abd80cdb18abf055bba207a92fc119
- `pass/ZTF.g.xml`: type excluded (.xml) 207388 93f3058382cab11609579f999178a527916a9f63f8be01dbca9ff1e46a9c0100
- `pass/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `pass/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c

`SHA256SUMS`: 5 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
