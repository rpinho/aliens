# Referee record: lifehbridge

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: How bright is the 2025–26 SPHEREx-synthesized W1/W2 compared with NEOWISE in Jan 2024 and Jan 2019?
* Headline: About 26 % (W1) and 35 % (W2) brighter than Jan 2024; only 6–7 % / 3–4 % above Jan 2019
* Numbers rerun: No script runs (`vega.fits` missing). README ranges recomputed from envelopes.csv (scale=all) and plate_result.csv: all four rows of the table match. 53/70 image-path gates passed. Tails 15.89 % → 1.144
* Referee notes: The W2 result depends on flat extrapolation beyond 4.98 µm (15.9 % of the W2 weight); with zero flux there it falls below the trigger (stated). Modern "WISE" fluxes are synthesized from multi-season spectra. False-alarm and recovery figures come from finite control lists. The 7 % summer-to-summer W1 change is post hoc and below the trigger

## Referee detail

- **Checks:** envelopes.csv with `scale=all` gives W1 vs Jan 2024 1.2571–1.2657, W2 1.3457–1.3564, W1 vs 2019 1.0634–1.0707, W2 1.0287–1.0369, matching the published-photometry rows after outward rounding. plate_result.csv gives 2024 W1 1.2649–1.2910, W2 1.3219–1.3253 and 2019 W1 1.0585–1.0676, W2 1.0220–1.0298, matching the remeasured rows. plate_gate 53/70 pass. tails.csv shows a 15.89 % W2 tail and a 1.144 zero-tail ratio (seasonal minimum). check.csv gives 282/122 stars. missing.csv 735/1140, 538/1140.
- **Caveats:** the comparison is between NEOWISE photometry and a synthetic W1/W2 built from SPHEREx spectra taken over several seasons, cross-calibrated by AllWISE field stars. W2 needs extrapolation beyond 4.98 µm. Ranges exclude systematics (stated). Nothing here dates the recovery between 2024 and 2025. The "2019 high" comparison is below the 15 % trigger, so "near its 2019 high" means "not distinguishable from it".

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `field.csv`: over 500 KB 2812400 a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d
- `frames.tbl`: type excluded (.tbl) 127627 a410eb261e62b8490e65079701b8767c5bf6b1835fa22fee0c1f810b4347027e
- `plate_field.csv`: over 500 KB 704701 7b4e4a04e8134d164c5729aeaa889bef0db7a29f86d40f1b23aa3d99a12f75ef
- `plate_loo.csv`: over 500 KB 600982 7dd86b727b607e62b7270ac280d07a899e49140c9a670748e23330dabc29ef04
- `standards.csv`: over 500 KB 527549 7e6bbf97752fdcdf94fdba459f944a77a6b935e64996abb80afd82d4249ba10f
- `vega.fits`: type excluded (.fits) 288000 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `allwise.csv` (2912178 bytes) sha256 3e419c92b68f15c7d439685c654529ee4b11d30aff629b25e04bc26df8a32c5a
* `stamps.npz` (4443237 bytes) sha256 ccdb38e8f4a23bd93bfe979e6d9b6d73b9a211416ab27b096b570b1f393031bf

`SHA256SUMS`: 8 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
