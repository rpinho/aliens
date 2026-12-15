# Referee record: lifehd5pos

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Do 29 disjoint (even-ranked) SPHEREx D5 frames support the fixed-source "mixed" model?
* Headline: No: the apparent support comes from fitting a circular Gaussian to a single unresolved source; with the effective PSF, S ≈ 0.19–0.26 < 0.5. Insufficient sensitivity to rule the mixed model out
* Numbers rerun: **referee.py reran and reproduced referee.csv byte-identical.** frames.py rebuilt the excluded `ref_frames.csv` and `field_sky.csv` byte-identical to the manifest hashes before stopping at ATLAS9. Joint scores (0.200/0.185/0.552/0.595, 0.258/0.243), R values, D5-only FP 22/219, 12/207, MAE 0.018″/0.271″/0.108″, ring wins 8/8, 578/586, 24/25, scrambles 1.59 %/0.45 % and lower limit 88.0 % all match
* Referee notes: The PSF diagnosis (REFEREE.md) came after the estimators disagreed (disclosed). The "worst baseline recovery" column reports the fixed-location trial; the gain variants go lower (e.g. 89/96 for "All, 25" in gate.csv `gain_min`). All variants miss the 95 % robustness requirement (stated)

## Referee detail

- **Reruns:** referee.py re-executed, and referee.csv was rewritten byte-identical. frames.py regenerated `ref_frames.csv` and `field_sky.csv` with the manifest hashes before stopping at ATLAS9.
- **Checks:** joint.csv matches every table row and the moment variants. gate.csv D5-only FP 22/219, 12/207. referee.csv target maee 0.0184″, mae0 0.2705″, maeg 0.1079″, hold_count 8/8, bright 578/586, all 24/25, hold_ratio 0.310. scramble.csv rotate 1.587 %, pair 0.449 %, lowerhit 0.880.
- **Caveats:** the estimator-disagreement diagnosis was post hoc (disclosed). Recovery fails the 95 % robustness rule even at point estimates. Gain variants recover fewer controls than the "worst baseline" column shows (gate.csv `gain_min` 89/96 for All/25). The conclusion "removes a reason to prefer the fixed source, cannot rule it out" is correctly limited.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af
- `field_sky.csv`: over 500 KB 1649275 5fea057d33875339636b0b49a90eb2538bc59837e8372ceb68cc5fbd45334287
- `gaussian.csv`: over 500 KB 1175942 b08890fc524e51579dcc4c58a1c8622a3e4e492b1d339701204a489015c35b71
- `ref_frames.csv`: over 500 KB 1189225 00ac9a0cdd62a48a84d28f695b0bf2ee6302dc0a48e96dacd3fc3306ce87c243
- `scores.csv`: over 500 KB 3005950 5251b30d78ab5436937db8d24c6eef02beb643562e0236fcc766ff82f5762e4e
- `w/cubicindiv2.csv`: over 500 KB 1533624 8952e85fe72fc99f77b1b165798ddc537592a2f5a54629bed43b30ff3de25dd7
- `w/fourierindiv2.csv`: over 500 KB 1529541 a276dbb4c66cf5567a89fcf8aa9800d25151f10f38e5d490e84715065a89029b

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `field.npz` (6200555 bytes) sha256 0bd912faa33a37adc56fa1035ae877392eb9754e7c9791db96a9d9218997f898

`SHA256SUMS`: 8 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
