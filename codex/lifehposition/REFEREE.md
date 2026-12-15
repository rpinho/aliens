# Referee record: lifehposition

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Could a fixed-sky (stationary) background source supply the variable W2/W1 light?
* Headline: No detected displacement. A stationary source near the star's mid-2019 position cannot be excluded; ≥85% sensitivity is reached only at ≥0.80″ (W2) / ≥1.00″ (W1) from that point
* Numbers rerun: Full replay (run, score, injection, validate, alternate, offset ×2 bands, independent, pair) from staged cutout npz: **every CSV byte-identical**; the regenerated excluded CSVs match their staged hashes
* Referee notes: The primary signed-motion gate failed and was replaced by an offset test before the target was examined (documented). The 0.80″ "≥85%" is 44/49 (95% binomial 78–97%). The moment estimator failed one split

## Referee detail

- **Question:** could a variable source fixed on the sky (supplying the flux above the faintest visit) produce the NEOWISE light curve while leaving the measured photocentre consistent with Gaia motion?
- **Rerun:** `run.py` (reduce from staged `field*.npz`) reproduced 97 W2 / 249 W1 controls. The regenerated `field1.csv`, `field2.csv` and `adjusted_field2.csv` match the SHA256 values in `_STAGING.txt`. `score`, `injection`, `validate`, `alternate`, `offset` (both bands), `independent` and `pair` all produced byte-identical CSVs. Each took under 3 s.
- **README numbers verified against the reruns:**
  - W2 displacement 0.135″/0.147″, exceeded by 58 and 56 of 97 controls, and by 17 and 18 of 40 bright controls.
  - W1 0.045″/0.074″, exceeded by 240 and 230 of 249.
  - The 0–1.5″ trigger table: 1, 11, 33, 44, 48, 49 of 49.
  - Fourier 43/49 and 46/49 at 0.70″/0.80″; 48/49 for the 2010 fixed-position case and 38/49 for 2026.
  - Ideal vs real evasive recovery 44/48 → 36/48.
  - Signed false alarms 10/97 and 40/249.
  - Pair 45/82 and 42/82.
- **Caveats for readers:**
  - (a) The preregistered primary test (signed motion coefficient) failed calibration. The study then switched to a 2-D offset test before opening the target. The switch is documented in OFFSET.md/SENS.md, but it is still a revised analysis.
  - (b) "≥85% recovery at 0.80″" rests on 44/49 (95% CI 78–97%). It is a sampled sensitivity, not an exclusion boundary.
  - (c) The moment estimator failed one of two splits (3/49).
  - (d) The phase-split localization varies from 0.111″ to 0.366″, so the fit gives no precise position.
  - (e) Inputs are private reductions of FITS frames whose hashes are listed in images*.json. The rerun starts from the extracted cutouts.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `adjusted_field2.csv`: over 500 KB 1190720 efd7bbacc0f96c079b8b2ae570e0586ce89992dd93ee92f4982e8658f637be12
- `field1.csv`: over 500 KB 4004223 ecdf9a3cb03fbace18a1978d23970371fa4b62f5e9ee80b07c40b3c443ddfd56
- `field2.csv`: over 500 KB 2304312 b48c54595d3580a8b472108c26be1fd2acdab40d63ddebda30b47de641cee596
- `frames.tbl`: type excluded (.tbl) 127627 a410eb261e62b8490e65079701b8767c5bf6b1835fa22fee0c1f810b4347027e

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `adjusted_field1.csv` (2078513 bytes) sha256 81c0fe61cd468d1407f3d4ede68fe4f5dd7f303059508a2bb3157638df3ebc88
* `field1.npz` (16253607 bytes) sha256 0e387c4bf85e3544a272d0d032e669d23d0298fbf7875c7bb370c1b5ecf81468
* `field2.npz` (15703171 bytes) sha256 ba211db266a962fa479a19079f01b8888848c810fef37a1dd0ea794c005ff9b8

`SHA256SUMS`: 7 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
