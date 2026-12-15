# Referee record: lifehband

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: What temperature cap or amplitude change does a fixed-spectrum or varying-area model need?
* Headline: A static positive cool-blackbody mixture needs a cap >627 K (630 K witness passes). Under a ≤ equilibrium temperature at 0.7852 M☉, it needs ≥2.0468× peak-to-trough amplitude
* Numbers rerun: No script runs (ATLAS9 FITS missing). Every README number checked against bound.csv, search.csv, ratio.csv, adverse.csv (75/75, 60/75, 47/75; omit #23 → 48/75), variable.csv, slopes.csv (2511/8192), energy.csv. All match
* Referee notes: The exclusion at 627 K has a margin of 0.03 % (bound 0.99969). Only 47/75 alternative atmospheres/R_V reproduce it, and at factor 1.30 the 555 K exclusion disappears. The amplitude floor drops to 1.08 at factor 1.30 and to 1.13 without the two optical points. Mass, distance and grey-grain equilibrium are assumed

## Referee detail

- **Checks:** the bound.csv Cent/joint/1.25/E ≤ 0.35 rows reproduce the README table exactly (0.88031 … 1.00041 and the IR-only column). The search.csv 630 K witness matches (E 0.08824041, scales 32.90142/24.91042, worst 1.249493, g/r residuals). The ratio.csv joint rows match the mass table (2.0468/2.0546, 0.10637/0.10870, 1.5007/1.51406; 1.7214, 0.06858, 0.6401; 2.4081/2.4170, 0.19339, 2.7201). adverse.csv: 75/75, 60/75, 47/75 bound < 1; omit #23 → 48/75 at 483.34 K; omit #58 → 75/75. slopes.csv: 2511.
- **Caveats:** the "cap above 627 K" clears unity by only 0.03 % and holds in just 47/75 atmosphere/extinction alternatives. "≥2.0468×" assumes 0.7852 M☉, the Gaia distance, a circular orbit at the Gaia rotation period (whose single-segment reliability is doubtful, per lifehphys) and grey isothermal grains. The bound weakens to 1.08× at factor 1.30. The README's own wording ("statement about fits in a model class … do not establish variability, a period … or an artificial origin") is appropriate.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `inputs/Ks.xml`: type excluded (.xml) 13567 ac4009af55a5dabbebfc04a40440075d41c36aceb78da3f240a314b8998ec7ac
- `inputs/ckm10_4000.fits`: type excluded (.fits) 69120 0480fe7bb718df1e10063dfad06e428e5af30440d54c7323061c37939a47908b
- `inputs/ckm10_4250.fits`: type excluded (.fits) 69120 51cf10a63ddad7ca6123d872aed33290e0cfc222460d83b25883de83ac8bedab
- `inputs/ckm10_4500.fits`: type excluded (.fits) 69120 50b64021aa61ce443a22e234175f16019770af7e6f4ba60f47d8127a35ccee9a
- `inputs/ckm10_4750.fits`: type excluded (.fits) 69120 dd423cd4cf7f93206b522d54a8745c4f9cd22b7023718b75577facd4d8f92869
- `inputs/ckm10_5000.fits`: type excluded (.fits) 69120 2fcfb4181873faae6838f33fef66be4e95e9d8c0716b8a351b3057b5ff411025
- `inputs/ckp00_4000.fits`: type excluded (.fits) 69120 9015ecd2129b7467db5e46ed4909b8b990f650328635855fd4bc4a2bbff1f948
- `inputs/ckp00_4250.fits`: type excluded (.fits) 69120 1ba4619b038d78268d9196fab5a7a571688a2c2c0cb491415f94c0d98772d789
- `inputs/ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af
- `inputs/ckp00_4750.fits`: type excluded (.fits) 69120 bad44ba513e6f957d70c6b114fbf7460e2e075274c3fae02eadf69793b7a06e0
- `inputs/ckp00_5000.fits`: type excluded (.fits) 69120 c89b206bb254360ff10cabfd0f6bab333e630129feafae6ad34f7300a93c5da5
- `inputs/ckp05_4000.fits`: type excluded (.fits) 69120 6a3ee9c3a696665e8708d440832269955af75f61c8221257a8a850a569b9a2ad
- `inputs/ckp05_4250.fits`: type excluded (.fits) 69120 f09b38ca3177ab1610dc19d7ac7b731ade94c1414d1f5d5989cfc43738c6f179
- `inputs/ckp05_4500.fits`: type excluded (.fits) 69120 e89f09d8f34060c530561803c1f1bb0ca0058042709481b4a2e5671f4013a770
- `inputs/ckp05_4750.fits`: type excluded (.fits) 69120 775a88220171b884fee294fd4cd7df4929ba96a93221bed3ba33427cb1af67d0
- `inputs/ckp05_5000.fits`: type excluded (.fits) 69120 2c4be3d6b5fcaa366f1ba83e4c28d495633ec88242000b0eaa9d467b4f508f51
- `inputs/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `inputs/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c
- `inputs/vega.fits`: type excluded (.fits) 288000 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `inputs/lab.npz` (2300497 bytes) sha256 90d90a5b767852e2b5e2b19d165bf29c2e4b9ea01efcf73d76f754e74deb7076

`SHA256SUMS`: 20 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
