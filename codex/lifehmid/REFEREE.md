# Referee record: lifehmid

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Do ZTF g/r exposures between the two critical SPHEREx epochs violate a slow single-dust model?
* Headline: ZTF g is 2.29× brighter than the model's maximum at L ≤ 0.25/day (≥2.09× with +0.10 mag)
* Numbers rerun: No script runs (`../private`, `pass/*.xml`). Recomputed 10^(0.4·(15.2486−14.3504)) = 2.287 and +0.10 → 2.086 from sign.csv. The table (0.535/0.567, 0.423/0.4535, 0.287/0.317, 0.176/0.205), ±0.25 → 0.492, native 0.540–0.572, ablation 0.117–0.122 and gate max 0.048 mag all match the CSVs
* Referee notes: The result rests on one SPHEREx pair (removing it drops the bound to about 0.12/day) and on an arbitrary L, a finite blackbody grid and equal unit weighting (all stated). lifehphys later shows that a static two-component spectrum removes the conflict

## Referee detail

- **Checks:** sign.csv g_min 15.2486 vs 14.3504 gives 2.287×, and +0.10 mag gives 2.086×. certificates.csv and results.csv reproduce the four-row table, the ±0.25 bound (0.4916), the native-band bounds (0.540–0.572) and the 1.30 bounds. ablate.csv: remove pair 0.1166/0.1217; only pair 0.458/0.493. gates_0.csv max held-out shift 0.0475/0.0400. external.csv has 43 controls.
- **Caveats:** the conflict exists only for the single-blackbody-plus-dust family under an imposed rate cap, and hinges on one SPHEREx exposure pair. The README states this clearly, and the later lifehphys/lifehfreeze/lifehfive studies show that a static two-component spectrum removes the conflict.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `long_field.csv`: over 500 KB 2812400 a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d
- `pass/SDSS.g.xml`: type excluded (.xml) 14873 ea4dc3871f0c5dcd9ef276fcebe5e9bca6abd80cdb18abf055bba207a92fc119
- `pass/ZTF.g.xml`: type excluded (.xml) 207388 93f3058382cab11609579f999178a527916a9f63f8be01dbca9ff1e46a9c0100
- `pass/ZTF.r.xml`: type excluded (.xml) 317585 754e2be11327a57dc7c3b04b264fad2209b31e3e2e6fff9789f9459836c13380
- `pass/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `pass/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c

`SHA256SUMS`: 6 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
