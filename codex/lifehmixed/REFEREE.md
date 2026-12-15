# Referee record: lifehmixed

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does a fixed sky point carrying only the variable 1000 K light match WISE + SPHEREx D6 astrometry?
* Headline: The target looks closer to co-moving (S = 0.114 vs 0.5 threshold), but the test misses the 95 % sensitivity requirement in plausible variants, so the mixed model stays open
* Numbers rerun: No script runs (ATLAS9 and >500 KB d/, w/, k/ files not staged). result.csv (R 0.578/1.059, η 0.0885, L 0.1526, S 0.114, alternates 0.172–0.258), leave.csv (0.057–0.201, overall max 0.327), trial.csv (60–64/65, null 1/65), nulls.csv (1.74 %/1.83 %) and chromatic/common-sky values match
* Referee notes: Retrospective test on known data. The 65 controls share one field and processing. Recovery of 62/65 just clears 95 % and the variants fall below it, so the stated "open" verdict is the right reading

## Referee detail

- **Checks:** result.csv gives R_WISE 0.5783, R_D6 1.0587 (Δ 0.480″), cross 0.100/0.101, η 0.0885, L 0.1526, S 0.1141, alternates 0.172/0.201/0.258 and an effective year of 2020.639. leave.csv gives a gauss/epsf range of 0.0575–0.2014 and an overall max of 0.3271. trial.csv non-null hits range 60–64/65 with every null at 1/65. nulls.csv gives 1.736 %/1.831 %.
- **Caveats:** retrospective, single-field controls, no fresh photon noise. The primary 62/65 clears 95 % by one star and the variants fall below it, so "remains open" is the right conclusion. The chromatic and Ks cross-checks are weak (stated).

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af
- `vega.fits`: type excluded (.fits) 288000 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa
- `d/control_measurements.csv`: over 500 KB 1732458 3ba82227e3d104a317d05c3c105d7b7cebe12074ded5eaf7b0182c65ab6e26b8
- `d/field_positions.csv`: over 500 KB 1644089 c98753e4798d61f271c457251bf5c427620b8fe4dbb5bb98e102db69f2ead8ed
- `d/field_wavelength.csv`: over 500 KB 1907823 f02a346968e109ce1d83d211d46bc24835da66c37fae9f0f88cd5ecdaec046b7
- `k/controls.csv`: over 500 KB 1311427 5b6ffc66b9f4372890e181c9daea3844b1586ecf4a816e21b59c37a4e1cd221b
- `w/cubicindiv2.csv`: over 500 KB 1533624 8952e85fe72fc99f77b1b165798ddc537592a2f5a54629bed43b30ff3de25dd7
- `w/fourierindiv2.csv`: over 500 KB 1529541 a276dbb4c66cf5567a89fcf8aa9800d25151f10f38e5d490e84715065a89029b

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `d/field.npz` (7883761 bytes) sha256 f6fa0f1a9d1612d2a8e1e81b81796b70bd3b31f38fff610b99fd055882eeaacc

`SHA256SUMS`: 9 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
