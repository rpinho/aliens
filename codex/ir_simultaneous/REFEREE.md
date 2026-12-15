# Referee report: ir_simultaneous

**Verdict: PASS-WITH-NOTES**

**Question.** Can a common continuum behind a *variable* extinction screen with varying brightness reproduce all 106 simultaneous SPHEREx fluxes of Hestia-2 within 1.25, and what optical changes would that imply?

**Headline.** Yes: one explicit history (53 instants, free amplitude and E(B−V) at each) fits every flux within 1.25 – a possibility proof only; the implied optical brightening (≥0.81 mag g, ≥0.63 mag r at one post hoc pair of epochs) is an unverified prediction because the optical comparison failed calibration

**Numbers rerun.** `witness.py` (53 certified time points) and `checks.py` (7 tests) run OK; every regenerated CSV/JSON is byte-identical to shipped. prediction_bounds.csv confirms 255 feasible shapes at tolerance 1.25 with minimum Δg 0.809 / Δr 0.629 mag; 1.20 → 1.654/1.300; 1.30 → bounds vanish (−0.034/−0.041). `history.py` and `consequence.py` could not run: field.csv missing, so the 29/31 comparison-star statistics (control_bounds.csv) and the 32/99 fixed-brightness flag rate were checked only against shipped CSVs.

**Referee notes.** Wording is explicit that this proves existence under a 1.25 tolerance with two free parameters per two fluxes (so it is nearly guaranteed and weakly informative; that is stated), the optical prediction is unverified and was selected post hoc (largest separation of predicted ranges), bounds vanish at tolerance 1.30, and E must reach ≥0.70 for few shapes (12 at E≤0.70, none at ≤0.35). Failed tests are retained (fixed-brightness classifier flags 32/99 stars; atmosphere/empirical injection recoveries 64.2%/88.2% < 90% so neither scored the target; ZTF timings ≤2.5 h apart, not simultaneous). No dust/technology inference.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `field.csv` | 1425608 | `7f5a403d29c5e774ad4336657e9d691795bf059acc1e46564207f4571e2a2486` | over 500 KB |
| `long_field.csv` | 2812400 | `a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d` | over 500 KB |
| `opt/ztf_20260117106979_000452_zr_c09_o_q1_psfcat.fits` | 161280 | `2c7f302ebd109873e4c6430c4ee18e54ce984f19ec70507c6b7d6d602132059f` | raw/archive data (.fits) |
| `opt/ztf_20260117171991_000452_zg_c09_o_q1_psfcat.fits` | 103680 | `63b0dd6d9d01ecb3ef67db03cfddd1abeb8ad273067a0db8b67b877c5658c0d7` | raw/archive data (.fits) |
| `opt/ztf_20260119206551_000452_zg_c09_o_q1_psfcat.fits` | 192960 | `13ae738175ebdaeb1d93faf5aeee504e6a17aa1ef6f64caef5952ced9b2a6573` | raw/archive data (.fits) |
| `opt/ztf_20260119270486_000452_zr_c09_o_q1_psfcat.fits` | 267840 | `1aebc404ef559be63b9c2ef7a97626049dbe708c834b170bcd8f1a3ace51329a` | raw/archive data (.fits) |
| `opt/ztf_20260121170509_000452_zr_c09_o_q1_psfcat.fits` | 262080 | `f764cfa93fb8b4246dd8878084dbb2687a3b05389cd24279973ae0b4f9b6c919` | raw/archive data (.fits) |
| `opt/ztf_20260121195938_000452_zg_c09_o_q1_psfcat.fits` | 218880 | `c026bd15adc8ac4fc2638feb1fb8a5f32708e8112f69e06fef58a43e54b603e0` | raw/archive data (.fits) |
| `opt/ztf_20260130127870_000452_zg_c09_o_q1_psfcat.fits` | 66240 | `fffe96e59a91fd1a049d9aa5ea06d737875f0f12af97f8730c21fda6177c3b74` | raw/archive data (.fits) |
| `opt/ztf_20260130167905_000452_zr_c09_o_q1_psfcat.fits` | 126720 | `1de5e2919fadd617f5c717a0393f20fdf0dfc32a4e630cc665c68dff38ca2e97` | raw/archive data (.fits) |
| `opt/ztf_20260201131100_000452_zg_c09_o_q1_psfcat.fits` | 100800 | `5a89301947a8bec9d112e90f56861375d10586795031ff4322d0135e2c841882` | raw/archive data (.fits) |
| `opt/ztf_20260201150058_000452_zr_c09_o_q1_psfcat.fits` | 146880 | `21dd3a3e1300be1ac2d228c3850afc4ab0584521ac456721348971a4aa8f7b02` | raw/archive data (.fits) |
| `opt/ztf_20260203130613_000452_zg_c09_o_q1_psfcat.fits` | 161280 | `9115ee431f270d9a925d333ff6822a6383880bd258568f5f84aa29db2f017df6` | raw/archive data (.fits) |
| `opt/ztf_20260203184421_000452_zr_c09_o_q1_psfcat.fits` | 239040 | `cd7ec840f4946e220de83bdf6817edb6de0a43b392f54cb1ac556dbc6b71ea47` | raw/archive data (.fits) |
| `opt/ztf_20260205150544_000452_zg_c09_o_q1_psfcat.fits` | 118080 | `4fb75e7e1e9b9eeaf0c8833873721e34bcb6602b4e36b542edcf7173bbf7d285` | raw/archive data (.fits) |
| `opt/ztf_20260205237650_000452_zr_c09_o_q1_psfcat.fits` | 123840 | `838b8b8205dc549820267799a6a705c9e96de4d9584f5b66771ffb4f2bf01f81` | raw/archive data (.fits) |
| `opt/ztf_20260208132072_000452_zr_c09_o_q1_psfcat.fits` | 282240 | `36775eea07ca2958b4fac3654fb5be178bd874f030429851219e754aba21f87a` | raw/archive data (.fits) |
| `opt/ztf_20260802404248_000452_zr_c09_o_q1_psfcat.fits` | 216000 | `a3def25c5ec4e1e4c8d1e7d66051526027dcb20ec08123c244ac7ce804fbc196` | raw/archive data (.fits) |
| `opt/ztf_20260802443391_000452_zg_c09_o_q1_psfcat.fits` | 132480 | `cbe140ece9da9905f6836c05d469e633fb35f1b501118033b2da213bcce41680` | raw/archive data (.fits) |
| `opt/ztf_20260803405579_000452_zg_c09_o_q1_psfcat.fits` | 103680 | `03644ed95216cbc500585c7912dc9b8e2e5b4dd3efde9a045e7c98e6f3eef5bf` | raw/archive data (.fits) |
| `opt/ztf_20260803441910_000452_zr_c09_o_q1_psfcat.fits` | 227520 | `d17d7f031e58b7c1d2bdfa1ddd1b0c6cf36677a27d9fe1cceb2b24ca2ba84ce0` | raw/archive data (.fits) |

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `field.csv` | 1425608 | 7f5a403d29c5e774ad4336657e9d691795bf059acc1e46564207f4571e2a2486 | bundle |
| `long_field.csv` | 2812400 | a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d | bundle |
| `opt/ztf_20260117106979_000452_zr_c09_o_q1_psfcat.fits` | 161280 | 2c7f302ebd109873e4c6430c4ee18e54ce984f19ec70507c6b7d6d602132059f | bundle |
| `opt/ztf_20260117171991_000452_zg_c09_o_q1_psfcat.fits` | 103680 | 63b0dd6d9d01ecb3ef67db03cfddd1abeb8ad273067a0db8b67b877c5658c0d7 | bundle |
| `opt/ztf_20260119206551_000452_zg_c09_o_q1_psfcat.fits` | 192960 | 13ae738175ebdaeb1d93faf5aeee504e6a17aa1ef6f64caef5952ced9b2a6573 | bundle |
| `opt/ztf_20260119270486_000452_zr_c09_o_q1_psfcat.fits` | 267840 | 1aebc404ef559be63b9c2ef7a97626049dbe708c834b170bcd8f1a3ace51329a | bundle |
| `opt/ztf_20260121170509_000452_zr_c09_o_q1_psfcat.fits` | 262080 | f764cfa93fb8b4246dd8878084dbb2687a3b05389cd24279973ae0b4f9b6c919 | bundle |
| `opt/ztf_20260121195938_000452_zg_c09_o_q1_psfcat.fits` | 218880 | c026bd15adc8ac4fc2638feb1fb8a5f32708e8112f69e06fef58a43e54b603e0 | bundle |
| `opt/ztf_20260130127870_000452_zg_c09_o_q1_psfcat.fits` | 66240 | fffe96e59a91fd1a049d9aa5ea06d737875f0f12af97f8730c21fda6177c3b74 | bundle |
| `opt/ztf_20260130167905_000452_zr_c09_o_q1_psfcat.fits` | 126720 | 1de5e2919fadd617f5c717a0393f20fdf0dfc32a4e630cc665c68dff38ca2e97 | bundle |
| `opt/ztf_20260201131100_000452_zg_c09_o_q1_psfcat.fits` | 100800 | 5a89301947a8bec9d112e90f56861375d10586795031ff4322d0135e2c841882 | bundle |
| `opt/ztf_20260201150058_000452_zr_c09_o_q1_psfcat.fits` | 146880 | 21dd3a3e1300be1ac2d228c3850afc4ab0584521ac456721348971a4aa8f7b02 | bundle |
| `opt/ztf_20260203130613_000452_zg_c09_o_q1_psfcat.fits` | 161280 | 9115ee431f270d9a925d333ff6822a6383880bd258568f5f84aa29db2f017df6 | bundle |
| `opt/ztf_20260203184421_000452_zr_c09_o_q1_psfcat.fits` | 239040 | cd7ec840f4946e220de83bdf6817edb6de0a43b392f54cb1ac556dbc6b71ea47 | bundle |
| `opt/ztf_20260205150544_000452_zg_c09_o_q1_psfcat.fits` | 118080 | 4fb75e7e1e9b9eeaf0c8833873721e34bcb6602b4e36b542edcf7173bbf7d285 | bundle |
| `opt/ztf_20260205237650_000452_zr_c09_o_q1_psfcat.fits` | 123840 | 838b8b8205dc549820267799a6a705c9e96de4d9584f5b66771ffb4f2bf01f81 | bundle |
| `opt/ztf_20260208132072_000452_zr_c09_o_q1_psfcat.fits` | 282240 | 36775eea07ca2958b4fac3654fb5be178bd874f030429851219e754aba21f87a | bundle |
| `opt/ztf_20260802404248_000452_zr_c09_o_q1_psfcat.fits` | 216000 | a3def25c5ec4e1e4c8d1e7d66051526027dcb20ec08123c244ac7ce804fbc196 | bundle |
| `opt/ztf_20260802443391_000452_zg_c09_o_q1_psfcat.fits` | 132480 | cbe140ece9da9905f6836c05d469e633fb35f1b501118033b2da213bcce41680 | bundle |
| `opt/ztf_20260803405579_000452_zg_c09_o_q1_psfcat.fits` | 103680 | 03644ed95216cbc500585c7912dc9b8e2e5b4dd3efde9a045e7c98e6f3eef5bf | bundle |
| `opt/ztf_20260803441910_000452_zr_c09_o_q1_psfcat.fits` | 227520 | d17d7f031e58b7c1d2bdfa1ddd1b0c6cf36677a27d9fe1cceb2b24ca2ba84ce0 | bundle |

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
