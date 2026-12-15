# Referee record: lifehwing

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does the suggested summer-2025 W2 deficit repeat in held-out D5 frames?
* Headline: No 6% deficit (the 4% test failed its gate). All four main ratios are opposite in sign, 1.031–1.045
* Numbers rerun: Full replay (synthetic, judge, target, check) incl. regeneration of excluded field.csv: **all SHA256SUMS OK**
* Referee notes: The opposite-sign ratios are not unusual: 209–222 of 245 controls fall below them, so the target is around the 85–91st percentile (not stated in the README). No test of an increase was preregistered (stated)

## Referee detail

- **Question:** is the summer-2025 W2 deficit suggested earlier present in held-out D5 (blue side of W2) frames?
- **Rerun:** full replay with `larger.csv` taken from lifehstd (same hash). Every SHA256SUMS entry passes, including the regenerated excluded field.csv.
- **Numbers verified:**
  - Gates: 2% trigger 16–19 false and 174–185 recovered (fail); 3% trigger 4–9 false and 203–211 recovered (pass).
  - Ratios: aperture 1.0307–1.0409, profile 1.0357–1.0452.
  - Seven east/west checks are also >1.
  - 56 leave-one-out cases with minimum 1.015, so no sign change.
  - Nearest-pair ratios 1.081–1.104.
  - Only 13 stars in the 3.98–4.25 μm subwindow.
- **Caveats:**
  - The `other` column shows that 209–222 of 245 controls have both ratios ≤ the target's. The target therefore sits around the 85–91st percentile, so the "opposite direction" result is ordinary scatter, not a detected increase. The README's statement that it "cannot prove a change of the opposite sign" is correct but understates this.
  - Only the blue end of W2 is covered (stated).

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `field.csv`: over 500 KB 2315074 8bfc5e5d8bf17c31052313bbdd633e56dea447b141b65c0e9f814255b6fd0002
- `larger.csv`: over 500 KB 1506460 b6f4d5a5941a93696d5e5a5e9594a5ba51a33c4e1005325a649a5211a6239b7c

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `allwise.csv` (2912178 bytes) sha256 3e419c92b68f15c7d439685c654529ee4b11d30aff629b25e04bc26df8a32c5a
* `field.npz` (17568016 bytes) sha256 223442ed1113e9458f99e567c7c278c875cdd2baf2a06d3d84902995bb377e4e

`SHA256SUMS`: 4 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
