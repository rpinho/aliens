# Referee record: lifehfreeze

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does the frozen static spectrum forecast nine withheld D3 (1.99–2.36 µm) fluxes?
* Headline: All nine within ×1.107 (aperture) and ×1.095 (PSF); no refit
* Numbers rerun: No script runs (ATLAS9). Independent recomputation from scores.csv: **2880/2880 permutations pass ×1.25; 16 (aperture) and 68 (PSF) permutations do as well or better on mean
* Referee notes: log error

## Referee detail

- **Checks:** metrics.csv (Cent, trim 3): worst flux 1.1068 aperture, 1.0942 PSF. Ratio worst 1.1103. n110 8/9 and 9/9. Median −3.51 % / +2.15 % with 6 positive. Bare star passes 7/9 and 2/9 at 1.25, with ratio ≥ 2.947.
- **Independent recomputation** (scores.csv, all 5! × 4! = 2880 within-summer permutations): all 2880 pass ×1.25; 16 aperture and 68 PSF permutations match or beat the actual order on mean |log error|; a constant equal to the median prediction passes at ×1.153 (aperture) and ×1.140 (PSF) and beats the model on median |log error| in aperture. This exactly reproduces the README's own power caveats.
- **Caveats:** the forecast is at wavelengths bracketed by D3 points already used in the lifehphys fit, so it is close to an interpolation. The tolerance has almost no discriminating power. The pre-registration order (freeze at 61c0449 before seeing the fluxes) cannot be verified from the staged folder. "Increase confidence" should be read as weak support. Nit: 1.1065 is reported as 1.107.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `inputs/ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `inputs/lab.npz` (2300497 bytes) sha256 90d90a5b767852e2b5e2b19d165bf29c2e4b9ea01efcf73d76f754e74deb7076

`SHA256SUMS`: 2 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
