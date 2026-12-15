# Referee record: lifeviscal

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Can a same-night VISIR B10.7 flux calibration be established from standards?
* Headline: 0.17917 mJy/ADU for the stated estimator; no astrometric validation
* Numbers rerun: Conversion table recomputed from beams.csv + zerop_cohen_Jy.txt (all radii, mean/alt sky): identical. controls.csv summaries match README
* Referee notes: reduce/transfer/controls/tests need raw FITS (and the excluded .tfits). The factor comes from 4–12 Jy standards and would be applied to a ~17 mJy source; linearity is untested (stated). There is no airmass/extinction correction

## Referee detail

- **Question:** what is a usable same-night VISIR B10.7 point-source flux scale, and do the standards constrain astrometry?
- **Rerun:** not possible for reduce, transfer, controls or tests (raw FITS needed). Recomputed from beams.csv and the ASCII Cohen catalog:
  - ADU/Jy for all apertures: 6142.4, 5555.3, 5648.9; bracket median 5581.3; range 5428–5849.
  - 0.17917 mJy/ADU, and 0.23741/0.19459/0.16169/0.15557 at the other radii.
  - Mean-sky 0.17997 and HCYCLE 0.17918.
  - controls.csv: blank SD 1.70–1.73 / 0.41–0.48; injection response 0.982–1.014 / 0.863–1.125; with a 3 px shift 0.739–0.965.
- **Caveats:**
  - There is no airmass or extinction term, and the science airmass is outside the standards' range.
  - The ~1000× flux extrapolation from Jy standards to mJy targets is untested for linearity.
  - The factor is estimator-specific (a 50% spread across apertures).
  - The two catalog formats are the same calibration (stated).
  - The astrometric limits are correctly stated.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.replay2/`: excluded dir (vendored/cache/git/raw)  
- `.lib/`: excluded dir (vendored/cache/git/raw)  
- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.replay/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 29 0a078d18da3eb86ac15514920b1423517a88b5a7d612557c649a483426fcff02
- `ima_std_star_cat.tfits`: type excluded (.tfits) 178560 96790e484b04b71362eb4bcfe6cb549698cba7745b9aff585d6786cd31dd3e5d
- `tools.html`: type excluded (.html) 37451 327571d88a23904e32a962fe893ce96ab0fab1d7325c362af9044212e9a1b19b

`SHA256SUMS`: 3 lines removed for files not published here, 1 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
