# Referee record: lifehphys

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Can a constant star + one thermal continuum fit all 156 SPHEREx fluxes and the ZTF g/r without fast change?
* Headline: Yes: 4500 K ATLAS9 + 1150 K, E(B−V) = 0.016, worst ×1.153 overall, ×1.074 on the January critical exposures, g/r within 0.063/0.050 mag. An existence proof; it fails historical WISE
* Numbers rerun: **kernel.py and line.py reran; line.csv and offset.csv byte-identical** (108/108 shifted line trials fail at every tolerance; 324 offsets, none accepted below cap). The rest is blocked (`Ks.xml`, `vega.fits`, ATLAS9). Recomputed from cert_spex.csv: max factor 1.15316, the January points sit at the 10th–63rd percentile of fit quality ("near the middle" is fair), and star + cool = total to 1e-7. cert_metrics, integ, physical (31.08 areas, 13.26 %) and transport (g −0.50 mag, 106 fails, 1.60×) match
* Referee notes: This is a fit, not a prediction (January known; stated). The fit needs about 13 % extra bolometric luminosity, misses W1/W2 by −0.42/−0.48 mag and W4 by +1.35 mag, and its stellar parameters disagree with Gaia GSP-Phot (4695 K, E(B−V) 0.08). Nit: `prediction.csv` holds the transported 800 + 250 K model, not the headline 1150 K fit (the headline numbers live in cert_spex.csv / cert_metrics.csv)

## Referee detail

- **Reruns:** kernel.py (random line controls, 0 non-identity scrambles accepted) and line.py re-executed. line.csv and offset.csv were rewritten byte-identical, confirming 108/108 shifted single-line trials fail at ×1.25, ×1.30 and ×1.5625, and 324/324 offsets with none accepted below the cap. controls.py printed its first two control lines before stopping at `inputs/Ks.xml`.
- **Checks:** cert_metrics.csv gives Cent 1.15316 / Allpix 1.15318, critical 1.07415 and full support 1.16637. cert_photo.csv gives g +0.0629, r +0.0497, W1 −0.419, W2 −0.477, W4 +1.354. integ.csv gives 1148.04 K, 1.15138, 1.07499, 0.06317 mag, and bb 1.23404/1.23406. physical.csv gives 0.737 R☉, 31.08 areas, 13.26 %. transport.csv gives g −0.50 mag, 106/156 aperture fails and January 1.596×. Independently from cert_spex.csv, the maximum factor is 1.15316 and the seven January exposures rank at the 10th–63rd percentile of fit quality, so "near the middle" is fair (slightly on the better side).
- **Caveats:** this is an existence proof by fitting, with January known. It needs about 13 % excess bolometric power and is inconsistent with Gaia stellar parameters and with historical WISE (W4 off by 1.35 mag). The README discloses all of this. Nit: the file named prediction.csv is the transported historical (800 + 250 K) model, not the headline fit.

## Reproduction trail
- `_scratch_A/<study>/`: untouched copies used for the replay attempts (any files the scripts rewrote are byte-identical to the originals).
- `_scratch_A/_tools/harness.py` and `_scratch_A/_tools/<study>.log`: per-script exit status, runtime, last error line, and changed/new-file lists.
- `_scratch_A/partial/lifehcal/`: stub-library rerun of checkstars.py (`candidate_shift_rerun.csv`, `stars_partial.csv`).
- The lifehfreeze permutation recomputation, the lifehphys cert_spex ranking, the lifeh2 gap/timing checks, the lifehmid flux ratios and the lifehbridge envelope ranges were inline pandas calls on the staged CSVs. Each takes a few lines and repeats as described above.

# Referee report, batch B (13 studies)

Blind referee, 2026-12-15. All reruns used `<local>` (Python 3.12), one at a time, on copies in `_scratch_B/<study>/`. No study folder was modified and nothing was downloaded. Where a script needed a file that was excluded from staging, I either ran only the stages that did not need it, or used a small driver in `_scratch_B/*.py` that replaced the extraction step (`cut`/`measure`) with a no-op so the existing CSV inputs were used. Each case is stated below. In `_scratch_B/lifehresolve` I replaced `fetch.py` with a two-line stub, because the original reads the excluded `queries/field` at import. In `_scratch_B/lifehwing` I added `larger.csv` copied from `../lifehstd` (identical SHA256 to the hash recorded in the staging log).

All 13 studies concern Hestia-2 (Gaia DR3 5628404318169472 / J025411.56+055258.2). None presents an unexplained feature as evidence of alien life. Every README explicitly says there is no evidence of technology.

## Summary table

| Study | Question | Headline claim | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| lifehposition | Could a fixed-sky (stationary) background source supply the variable W2/W1 light? | No detected displacement. A stationary source near the star's mid-2019 position cannot be excluded; ≥85% sensitivity is reached only at ≥0.80″ (W2) / ≥1.00″ (W1) from that point | PASS-WITH-NOTES | Full replay (run, score, injection, validate, alternate, offset ×2 bands, independent, pair) from staged cutout npz: **every CSV byte-identical**; the regenerated excluded CSVs match their staged hashes | The primary signed-motion gate failed and was replaced by an offset test before the target was examined (documented). The 0.80″ "≥85%" is 44/49 (95% binomial 78–97%). The moment estimator failed one split |
| lifehrecur | Does the summer-2025/2026 D4 (≈W1) brightness ratio recur in held-out SPHEREx frames? | D4 ratio 1.051–1.062 on all accepted paths; D5 unopened (gate failed); D2 trigger not robust | PASS-WITH-NOTES | check.py; gate + decision stage via driver from field.csv/object.csv: gate.csv, decisions.csv, coverage.csv, winter.csv, repeat.csv all hash-match | The frames are from the same visits as the earlier analysis, so this is not an independent epoch (README says so). fixed.py (static-template stress) needs the excluded ckp00_4500.fits; compare.py needs the excluded first_field.csv; stamp extraction needs the excluded field.npz |
| lifehrep | Do two skipped D3 frames near the leverage point preserve the D6/D3 tension with a slow-dust model? | Both new frames together give L-bounds 0.34–0.72 > 0.25 under all four tolerance and extraction settings; the original frame alone was method-dependent | PASS-WITH-NOTES | Local gate (control.csv, gate.txt=False) and target contrast (contrast.csv) recomputed via driver from controls.csv/candidate.csv: identical | LP bounds (models.csv, single.csv) cannot be rerun because pass/*.xml filter curves were excluded; I checked them against the README only. The revised gate was frozen after the first gate failed (documented). The cap L=0.25 has no physical basis (README says so) |
| lifehresolve | Do 1999/2000 2MASS Ks images show a centroid shift toward the hypothesized fixed location? | Measured shift +0.062″/−0.001″ vs a 0.12×sep trigger; 30% injections recovered 302/308 and 66/68 with 5/308 and 0/68 false triggers | PASS-WITH-NOTES | run.py, run.py --local, target.py, window.py, check.py (catalog-WCS loop skipped): all outputs hash-match, including the regenerated excluded localcontrols.csv | The constraint is at 2.16 μm in 1999–2000, not at W2 in 2014–24 (stated). "Independent" images share pipeline and optical reference (stated). The fixed location (0.4696″, from lifehlow) is not the same as lifehposition's R_eff (0.371″) |
| lifehrot | Does Hestia-2 keep Gaia DR4's 23.60 d rotation signal in post-Gaia ground photometry? | No: ASAS-SN g 0.81 mmag, ZTF g 3.19 mmag vs Gaia 20.61 mmag; a 2026-only 31.8 mmag hint is fragile | PASS-WITH-NOTES | design, analyze, tess, year, robust, fresh, transit, thermal + inline replay assertions: all hash-match | field.py (comparison-star subtraction, the 31.43 vs 1.49 mmag result) cannot run because inputs/field/*.csv were excluded; if run it crashes and leaves an empty comparisons.csv. The exclusion is for a coherent sinusoid in g/r, not in Gaia G |
| lifehseason | Does the red D6/D3 colour persist in summer 2025 and 2026, and does a ZTF i point challenge a slow dust model? | D6/D3 relative to field 2.81/2.87 (2025) and 2.96/2.92 (2026); at ×1.25 no slow solution reaches observed i=13.083 | PASS-WITH-NOTES | IR gate (ircheck.csv) and signal.csv recomputed via driver from controls.csv/candidate.csv: identical | LP, projection and verify stages cannot be rerun (pass/*.xml excluded). The README table quotes projection.csv (242/250/266/277 shapes), whereas models.csv/analytic.csv count 250/254/277/279 shapes on a different pre-filter. "1.64×" is 1.649 (rounds to 1.65). The speed cap is illustrative |
| lifehstd | Would a uniform D3/D6 calibration error of the needed size show up in neighbouring stars? | 47 matched stars give multipliers 1.00–1.04 (99% upper ≤1.060, ×1.05 ≤1.113), below the required 1.131 (aperture) / 1.174 (profile) | PASS-WITH-NOTES | Gate stage (summary.csv, stress.csv) recomputed from stars.csv: identical to 5e-9 | The photometric transfer (stars.csv itself) needs the excluded raw/ (CK spectra, Vega, SVO, catalogs). Adversarial template choice makes aperture overlap the requirement (1.1355 > 1.1307), which the README states |
| lifehvisir | Inventory and integrity check of the ESO VISIR B10.7 data for the target | 56 science + 6 standard files verified; no flux or detection claim | PASS-WITH-NOTES | No script can run (all read ../raw FITS). Metadata recounted from CSVs: 56 files / 331,070,609 B, 6 / 35,733,312 B, 138 night rows, ABBA×14, 04:27:07–05:24:55, airmass 1.162–1.213, standard airmasses, throws, cycles, EXPTIMEs: all match | The checksum and bit-flip claims cannot be checked here. replay.sh relies on `git diff`, so it cannot run in the staged copy |
| lifehwing | Does the suggested summer-2025 W2 deficit repeat in held-out D5 frames? | No 6% deficit (the 4% test failed its gate). All four main ratios are opposite in sign, 1.031–1.045 | PASS-WITH-NOTES | Full replay (synthetic, judge, target, check) incl. regeneration of excluded field.csv: **all SHA256SUMS OK** | The opposite-sign ratios are not unusual: 209–222 of 245 controls fall below them, so the target is around the 85–91st percentile (not stated in the README). No test of an increase was preregistered (stated) |
| lifehwise | Can one fixed star + steady cool + variable warm blackbody fit 26 years of photometry? | Yes: 62 (Tw,Tc) pairs at strict tolerances (960–1030 K / 190–280 K); warm+cold = 14.1% of stellar power now | PASS-WITH-NOTES | No script can run (all import template.py, which needs the excluded vega.fits, ckp00_4500.fits, pass/*.xml). Every README number checked against solutions/limits/ranges/energy/residuals/area CSVs: all match | The existence claim rests on verify.py/fixedcheck.py, which cannot be rerun here. The word "conventional" in the title goes beyond the text: the model needs ~14% of stellar luminosity reprocessed and has no established physical origin |
| lifeviscal | Can a same-night VISIR B10.7 flux calibration be established from standards? | 0.17917 mJy/ADU for the stated estimator; no astrometric validation | PASS-WITH-NOTES | Conversion table recomputed from beams.csv + zerop_cohen_Jy.txt (all radii, mean/alt sky): identical. controls.csv summaries match README | reduce/transfer/controls/tests need raw FITS (and the excluded .tfits). The factor comes from 4–12 Jy standards and would be applied to a ~17 mJy source; linearity is untested (stated). There is no airmass/extinction correction |
| lifevisfield | Is there a repeatable four-beam signal in the VISIR science field? | One compact ~17 mJy signal at (410,305) repeats in discovery and held-out halves; no other peak replicates | PASS-WITH-NOTES | completeness.py rerun from m/q caches: completeness.csv/.txt byte-identical; held-out family counts [1,107,119,68] and grouped ranks 1/4…1/128 recomputed from events.csv/m.cache | detect/verify/morphology/stress need raw FITS or the excluded f.cache.npy. This is a pointed observation of the target, so finding one source near the pointing is expected; the README correctly makes no identification. Per-event matched flux trends with time (ρ=0.73, verify.txt), which the README notes only as the half split |
| lifevispoint | Can ESO metadata tie VISIR detector pixels to absolute sky positions? | No: no acquisition image; guide-corrected hold-out misses all >0.5″ (RMS 0.966″) | PASS-WITH-NOTES | Hold-out arithmetic recomputed from beams.csv + offsets in result.txt: all RMS/miss values reproduce to 1e-4; the guide-permutation ranking reproduces | The archive-query and Gaia-match parts need the excluded raw/ (TAP JSON, headers) and cannot be checked here. This is a negative (null) result, so the risk of overclaiming is low |

## FATAL items

None. No study has a headline that fails to follow from its code and results, no rerun number differed, and no study presents an unexplained feature as evidence of alien life or technology.

These are not fatal, but readers should know them:
1. Four studies (lifehvisir, lifewise, lifevispoint, and the photometric stage of lifehstd) cannot be rerun from what was staged at all. Only consistency between their README and result files was checked.
2. Several replay.sh scripts cannot run as written in the staged copies. Their SHA256SUMS lists include excluded files, or they rely on `git diff` or a `../env` interpreter. lifehrot's field.py truncates comparisons.csv to 0 bytes before it crashes when its inputs are missing.

## Detailed notes per study

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `catalogs/allwise_p3as_psd.url`: type excluded (.url) 240 f1ccea1017076b9c2fc22ea328b0ade99d0b982d2dcd4a49418eec8a2c2b62bf
- `catalogs/catwise_2020.url`: type excluded (.url) 236 24a2dee9c07f5897d26bc86ecbff72972eb12ec7605173e4ec81724465fcb03b
- `catalogs/class.url`: type excluded (.url) 172 bca56ed2883c8ba7a997274a1bf3c495fec6685e217605fc65815f18e0521311
- `catalogs/dr3.url`: type excluded (.url) 249 32eb200e002dff988e9d5fbe123946746c1d3b52c95a2091c928fb4a6d3e2288
- `catalogs/dr4.url`: type excluded (.url) 249 f4f45c044ea91fd5cef84faa604a736f01e29409ed7b2b820c3688286884f948
- `catalogs/dr4_ap_class_ir.url`: type excluded (.url) 159 ab3f35e4f4c5ac7bbd0545170a70c2faeab42b1b258e077c7ccec92b8ba7da66
- `catalogs/dr4_ap_emission.url`: type excluded (.url) 159 c67c403e3d1e2303858ccd9b10b70434c6313f6d9a8ed20e20cca56e8d2ee397
- `catalogs/dr4_ap_rvs.url`: type excluded (.url) 154 b5b4010cd31bf20ebb716419bbba7eed4be68cdaede04f834aaf56263e5d445c
- `catalogs/dr4_ap_xp.url`: type excluded (.url) 153 c29c491c8eb38f0bb5a04e0d3cfadfcf26552d122427dd6852132a6f5bf3542b
- `catalogs/dr4_nss_multiplicity.url`: type excluded (.url) 164 e6dda70101cfe5a7cbd20b97682b0b39b1547b299d5235e087c299cd65a385b8
- `catalogs/dr4_tables.url`: type excluded (.url) 177 3fbd64efad95dae15eac03f7a0bbcce404b38cdee82e0bf074bd99d2ae6299fb
- `catalogs/dr4_vari_rad_vel_statistics.url`: type excluded (.url) 171 485d47058e788f662887375351c456c58c7f765f8d4ad50fe254f28e9b8ceec6
- `catalogs/dr4_vari_rotation_modulation.url`: type excluded (.url) 172 883af3dc33cce08d5eadce47bf2f92adb8c9299bccb33ccebc968d4faa658ea0
- `catalogs/dr4_vari_yso.url`: type excluded (.url) 156 44be4bfedc1afbc229d94542adae0398676592fc5f3e85887d2fa17112d1d253
- `catalogs/dr4var.url`: type excluded (.url) 170 a2d44fa9e038f81d84351274c0cd11f7c92bde2e39228d959ca6e0d6f39ebe81
- `catalogs/fp_psc.url`: type excluded (.url) 230 06eeeb890779ad61202892e82c597dd2b842b375b8f111fc7b19a2ca16f930ff
- `catalogs/simbad.url`: type excluded (.url) 292 49e15c0a8336cfce9c39527599e896453a8290df3e5e523f9825daf6c87e31d1
- `catalogs/vari_classifier_result.url`: type excluded (.url) 170 3d3adc54fdc0f55078cd7109a5d30530f6fe51785799d4d10ab89586e06a5b0d
- `catalogs/vari_rotation_modulation.url`: type excluded (.url) 172 3efdbd5ac19f9f7edbd2c168d810a9f679ac7090c052bef948e43715db641a3f
- `catalogs/vari_summary.url`: type excluded (.url) 160 e0d4bfdf3b37b9ce84c953ebedc34e30991fca851b7d194306056c4715309996
- `inputs/Ks.xml`: type excluded (.xml) 13567 ac4009af55a5dabbebfc04a40440075d41c36aceb78da3f240a314b8998ec7ac
- `inputs/ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af
- `inputs/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `inputs/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c
- `inputs/vega.fits`: type excluded (.fits) 288000 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `inputs/lab.npz` (2300497 bytes) sha256 90d90a5b767852e2b5e2b19d165bf29c2e4b9ea01efcf73d76f754e74deb7076

`SHA256SUMS`: 26 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
