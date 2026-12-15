# Referee record: lifehrot

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does Hestia-2 keep Gaia DR4's 23.60 d rotation signal in post-Gaia ground photometry?
* Headline: No: ASAS-SN g 0.81 mmag, ZTF g 3.19 mmag vs Gaia 20.61 mmag; a 2026-only 31.8 mmag hint is fragile
* Numbers rerun: design, analyze, tess, year, robust, fresh, transit, thermal + inline replay assertions: all hash-match
* Referee notes: field.py (comparison-star subtraction, the 31.43 vs 1.49 mmag result) cannot run because inputs/field/*.csv were excluded; if run it crashes and leaves an empty comparisons.csv. The exclusion is for a coherent sinusoid in g/r, not in Gaia G

## Referee detail

- **Question:** is Gaia DR4's 23.60 d rotation modulation (20.61 mmag) present in post-Gaia ASAS-SN and ZTF?
- **Rerun:** design, analyze, tess, year, robust, fresh, transit and thermal all reproduce their hashes, and the replay.sh inline assertions pass.
- **Numbers verified:**
  - Amplitudes 0.81/3.19/2.31 mmag; tails 0.948/0.535/0.583.
  - Control recoveries 8192/7858/7768.
  - Robust injection floor ≥19.46 mmag; 2026 season 31.79 mmag at phase −0.274.
  - Slope-term peak moves to 66.18 d.
  - Forecast extrema; thermal 0.149 au, 483 K, 684 K, ratio 32.
- **Not rerunnable:** field.py's comparison-star step (inputs/field/*.csv excluded). The 31.43 vs 1.49 mmag and 12-star results are therefore unchecked. If field.py is run without those inputs, it truncates comparisons.csv before crashing.
- **Caveats:**
  - "Does not maintain" means that a coherent ~20 mmag sinusoid at that period, with any phase, is absent from the g and r windows. It is not a claim about Gaia's own data, or about a weaker or evolving signal. G and g amplitudes need not be equal.
  - The 2026 hint was selected post hoc and is fragile (stated).
  - The 2026 forecast is a falsifier, not a result.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `inputs/ap_rvs_epoch.url`: type excluded (.url) 160 0da29c248d3bf473d1971990130676f4f4d15b0fea46c3379ad08c35067cea4a
- `inputs/ap_xp_epoch.url`: type excluded (.url) 159 8dd2b51162bf0e9c0eade56fed544219f99b68be1132966231193ac698397eda
- `inputs/dr4_vari_rotation_modulation.url`: type excluded (.url) 172 883af3dc33cce08d5eadce47bf2f92adb8c9299bccb33ccebc968d4faa658ea0
- `inputs/ztf_exposure.out`: type excluded (.out) 77518 778751bf8cdc16d9d44d3cbd36ce3bf357f24cf51176bd7535f5d249b4ab0443
- `inputs/field/5609575181545216.csv`: over 500 KB 1220814 7d4948ba3d96321f0b0caf062bada9dc8cebf749ebcbdddf0fbeaef548360877
- `inputs/field/5619402066720000.csv`: over 500 KB 1522652 fe209faba8736aadb4bad8d171c306a26ae0583bfba87c3f16d9a4332406f429
- `inputs/field/5619711304366336.csv`: over 500 KB 1434583 2563e238742797e9f031ec2d47b2a7b989df865b308c2a3c54ad5b542e992a11
- `inputs/field/5620020542011264.csv`: over 500 KB 1420516 62aac55b19c2f8a6f634c833fa498c94cbba9cb94c73598d3ac75d24ca08b90b
- `inputs/field/5623250357415168.csv`: over 500 KB 1360641 cd2b5194aa93b29c651be2a8a880a886abe8e365fce38bb37dd7a65b392d4c8c
- `inputs/field/5623765753489152.csv`: over 500 KB 949438 4a6a27e76fb97d7cc0fa1bbc0a726f76cb5a6e80e36c6aeca51af7a471cd312c
- `inputs/field/5625037063807744.csv`: over 500 KB 1189952 d51b898fd6a8df8097fc508b02afdad0dcd2ab40092e89dfc279dec2ec953ac2
- `inputs/field/5629400750579968.csv`: over 500 KB 1506806 5fe0373b86e1da75f5d57f712d15cdca4f6ea9d4ad60a8fcef2b7f2f4de81826
- `inputs/field/6375762987366528.csv`: over 500 KB 1245099 c97f4539b42bac35ef33895dac2a8292dfaca1589b68bb1ce0c3e28cb782060c
- `inputs/field/6377412254845184.csv`: over 500 KB 1498411 520e20735ba177dc92e4835707be2f99353d4d74ec1b5813df4830f088972f91
- `inputs/field/6379920515745024.csv`: over 500 KB 1524456 602e02930283939089af01dab02254fed99f8f9b3b8b3e12d4a53e31d9457d61
- `inputs/field/7885976567906432.csv`: over 500 KB 1524251 176170bb9c6b027fbd4e0844f84ca23095ec8423dc09c7843dfc0f21dab066c7

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `inputs/tess.npz` (5122863 bytes) sha256 d8b336fd5b2cbc531a80f7e293f9566188bb904a0d227a352773adf5a55fd48f

`SHA256SUMS`: 17 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
