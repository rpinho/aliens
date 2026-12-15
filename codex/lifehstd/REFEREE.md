# Referee record: lifehstd

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Would a uniform D3/D6 calibration error of the needed size show up in neighbouring stars?
* Headline: 47 matched stars give multipliers 1.00–1.04 (99% upper ≤1.060, ×1.05 ≤1.113), below the required 1.131 (aperture) / 1.174 (profile)
* Numbers rerun: Gate stage (summary.csv, stress.csv) recomputed from stars.csv: identical to 5e-9
* Referee notes: The photometric transfer (stars.csv itself) needs the excluded raw/ (CK spectra, Vega, SVO, catalogs). Adversarial template choice makes aperture overlap the requirement (1.1355 > 1.1307), which the README states

## Referee detail

- **Question:** would the D3/D6 multiplier needed to reconcile the January exposures appear as a common offset in 213 field stars with 2MASS/AllWISE-predicted colours?
- **Rerun:** the `gates()` stage was re-executed from stars.csv. summary.csv and stress.csv agree to within 5e-9 (the residual is CSV rounding).
- **README numbers verified:**
  - 47-star CK 1.0435 (1.0170–1.0596) aperture and 1.0298 (1.0014–1.0426) profile; Planck and slope rows.
  - Local 22-star 1.0209/0.9982, upper 1.0922 → 1.1468.
  - exact.csv CKhi 1.08146 → 1.13553 (overlaps 1.13065).
  - Requirements from models.csv: 1.13065/1.17444, 1.14223/1.18700, and 1.03869/1.07839 at 1.30.
- **Not rerunnable:** run.py, measure() and verify.py (excluded raw/ spectra, responses and catalogs).
- **Caveats:**
  - The "required" multiplier inherits the arbitrary L=0.25 cap from lifehcal.
  - Under adversarial template choice, or at tolerance 1.30, the field stars no longer exclude the correction (stated).
  - Stars on the same images share calibration.
  - There is no test at the target's detector location (stated).

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `raw/`: excluded dir (vendored/cache/git/raw)  
- `validation.csv`: over 500 KB 653069 dd7e62823e3a15683c0f487c60dd66392e55215c291e552e9031dab3bebaee59

`SHA256SUMS`: 104 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
