# Referee record: lifehcolor

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Using field analog stars, how much of the 2011 W2 low-state light is non-photospheric, and does a single stationary source explain the excess plus the variability?
* Headline: About 40–47 % of the 2011 W2 light is excess (photosphere 53–60 %). A single stationary source predicts far more drift than seen; a split with a variable background interloper plus a co-moving steady excess remains open
* Numbers rerun: Pipeline blocked (larger/merged/unwise.csv and ATLAS9 not staged). motioncheck/baseline.py rebuilt the excluded `field2.csv` and `adjusted_field2.csv` **byte-identical** to the staging-manifest hashes before stopping. Table values (11.064/10.949/11.018; 46.8/40.8/44.5 %; 37.2/34.2/37.5 %; direct 46.0/39.9/44.3 %; K 33.1 %, 30.9 %), FP 11/0/1 of 688, amplitudes 0.049–0.078, ≥106/107, mixed 0.088/0.130 and 97/96 of 107 all match the CSVs
* Referee notes: The headline states the excess as fact, but it is an analog-based estimate. Allowing the largest G-model residual leaves only 6.8 %, and a 20 % photospheric scale shift leaves 16.7 % (stated in the body, not the headline). "Binomial 95 % lower bound 94.9 %" is the two-sided Clopper–Pearson value; one-sided it is 95.6 % (nit). Motion trials share pixels and calibration

## Referee detail

- **Checks:** performance.csv `main` rows give targetmag 11.064/10.949/11.018, target_fraction 0.468/0.408/0.445 and floor975 0.372/0.342/0.375. FP 11/688, 0/688, 1/688. direct.csv gives excess 0.460/0.399/0.443, K p975 0.331, maxall 0.309. adversary.csv K × 1.04 gives 0.278 and × 1.20 gives 0.167, matching the "27.8 % / 16.7 %" sensitivity. motioncheck/measure.csv base models give η 0.0486–0.0780 (40 %: 0.055/0.060). gates.csv minimum cubic/FFT recovery across base and stress models is 106/107 with 0 FP. The mixed model has amplitudes 0.088/0.130 and fixed-location cubic recovery 97/96. bounds.csv shows 106/107 → 0.949.
- **Partial rerun:** motioncheck/baseline.py regenerated `field2.csv` and `adjusted_field2.csv`, whose hashes equal those in `_STAGING.txt`, before failing on the unstaged `unwise.csv`.
- **Caveats:** the headline excess fraction is an empirical-analog estimate, not a physical lower bound (the body says so; the title does not). Reddening, metallicity, multiplicity or spots could shift it, and the most adverse single G residual leaves 6.8 %. The "95 % lower bound" quoted is the two-sided value. The stationary-source rejection applies only to the tested fractions and offsets. The README rightly keeps the variable-interloper split open.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `Ks.xml`: type excluded (.xml) 13567 ac4009af55a5dabbebfc04a40440075d41c36aceb78da3f240a314b8998ec7ac
- `ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af
- `held1.csv`: over 500 KB 663559 9acd398495c87868261cb79fae9325a5487a7c52e3f02cf5ef3e8385a2bc067f
- `held2.csv`: over 500 KB 663807 f09980e183f53d64cbb66e3cb6c07a02e3246a0aa5ee5dc0afdbf9494e63d35f
- `larger.csv`: over 500 KB 1506460 b6f4d5a5941a93696d5e5a5e9594a5ba51a33c4e1005325a649a5211a6239b7c
- `merged.csv`: over 500 KB 1660033 667503f306f366ff55de218197d293f65b59eebef8ae5d5437878b88682cd03e
- `twomass.csv`: over 500 KB 2091788 b6313800b381f0a42fe9ff669e4adc37a1f6468cee3cdaecae6773a889edc4da
- `unwise.csv`: over 500 KB 2056042 12082b7551b07960832de86766e74b2a7039dd13a4cce5ce839f3561727cf1d6
- `vega.fits`: type excluded (.fits) 288000 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa
- `motioncheck/adjusted_field2.csv`: over 500 KB 1382609 28ea9108cff0df7f8806e8199a2176886f53522d21bb2195f8f9d2f0fccd6318
- `motioncheck/cubicindiv2.csv`: over 500 KB 1533624 8952e85fe72fc99f77b1b165798ddc537592a2f5a54629bed43b30ff3de25dd7
- `motioncheck/field2.csv`: over 500 KB 2675161 d71a1a24b872524cf0a29fbbcdaab1e93c4a7ecfab5bd0f4186847e66781e583
- `motioncheck/fourierindiv2.csv`: over 500 KB 1529541 a276dbb4c66cf5567a89fcf8aa9800d25151f10f38e5d490e84715065a89029b
- `motioncheck/unwise.csv`: over 500 KB 2056042 12082b7551b07960832de86766e74b2a7039dd13a4cce5ce839f3561727cf1d6

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `allwise.csv` (2912178 bytes) sha256 3e419c92b68f15c7d439685c654529ee4b11d30aff629b25e04bc26df8a32c5a
* `motioncheck/field2.npz` (17406471 bytes) sha256 b47d20291049dbc85375ebfa0277b97eb46a2ad77de778508bd2d0ada0af03c3
* `motioncheck/object2.npz` (2196535 bytes) sha256 c44dbce3a29b19427b6bcaab1d67de5878e0b938fe9b583685fe5d09ec60db17

`SHA256SUMS`: 17 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
