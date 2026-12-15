# Referee record: lifehcal

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: How large a shared D3/D6 calibration correction would let a slow single-dust history fit?
* Headline: Aperture +14.23 % or profile +18.70 % relative D3/D6 correction suffices (L = 0.25, factor 1.25)
* Numbers rerun: Pipeline blocked (`pass/g.xml`). Partial rerun of checkstars.py with a stub library on the staged controls/candidate data reproduces candidate_shift.csv (−2.39 %, +4.66 %) and every `controls` row of stars.csv to 5e-13. The table and split (6.88 %/6.43 %) check against certificates.csv. Validation-site numbers (7.14 %/6.05 %, 19.5 %/16.6 % false, 66.0 %/67.6 % power) match stars.csv; their input `validation.csv` was not staged
* Referee notes: Brackets depend on the illustrative L = 0.25 and the equal unit weighting. The differential controls have about 66 % power and 17–20 % false triggers at 14 %, and cannot see a common bias (stated). This is a "what would be needed" result, not a measured bias

## Referee detail

- **Checks:** certificates.csv reproduces the table (aperture 1.13065–1.14223 / 1.03710–1.04826; profile 1.17444–1.18700 / 1.07120–1.08344; 1.30 rows; D3-only profile 1.17740–1.18675). √1.14223 gives +6.88 % / −6.43 %. The relaxed single-g bounds are 1.1069 / 1.1113, which the README rounds down to 10.68 % / 11.13 %.
- **Partial rerun:** checkstars.py re-executed with a stub `rates` module (same Planck form) on the staged `controls.csv` and `candidate.csv`. candidate_shift.csv reproduced exactly, and the 9 control-site rows of stars.csv agree to 5e-13. The validation-site rows (the README's 121 held-out stars) need the unstaged validation.csv; their staged values match the README.
- **Caveats:** this is a sufficiency calculation under an arbitrary rate cap. The empirical controls have poor power (66–68 %) and high false rates (17–20 %) for a 14 % change, so the data cannot say whether such a bias exists (stated).

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `validation.csv`: over 500 KB 653069 dd7e62823e3a15683c0f487c60dd66392e55215c291e552e9031dab3bebaee59
- `pass/SDSS.g.xml`: type excluded (.xml) 14873 ea4dc3871f0c5dcd9ef276fcebe5e9bca6abd80cdb18abf055bba207a92fc119
- `pass/ZTF.g.xml`: type excluded (.xml) 207388 93f3058382cab11609579f999178a527916a9f63f8be01dbca9ff1e46a9c0100
- `pass/ZTF.r.xml`: type excluded (.xml) 317585 754e2be11327a57dc7c3b04b264fad2209b31e3e2e6fff9789f9459836c13380
- `pass/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `pass/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c

`SHA256SUMS`: 6 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
