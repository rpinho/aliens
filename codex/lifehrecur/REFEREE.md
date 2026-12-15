# Referee record: lifehrecur

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does the summer-2025/2026 D4 (≈W1) brightness ratio recur in held-out SPHEREx frames?
* Headline: D4 ratio 1.051–1.062 on all accepted paths; D5 unopened (gate failed); D2 trigger not robust
* Numbers rerun: check.py; gate + decision stage via driver from field.csv/object.csv: gate.csv, decisions.csv, coverage.csv, winter.csv, repeat.csv all hash-match
* Referee notes: The frames are from the same visits as the earlier analysis, so this is not an independent epoch (README says so). fixed.py (static-template stress) needs the excluded ckp00_4500.fits; compare.py needs the excluded first_field.csv; stamp extraction needs the excluded field.npz

## Referee detail

- **Question:** in 120 SPHEREx frames disjoint from earlier work, does D4 (≈W1) show summer 2025 brighter than summer 2026 by >4% after field calibration?
- **Rerun:** `check.py` reproduced repeat.csv. A driver (`_scratch_B/recur_drv.py`) ran `prepare` and `trial` with the extraction step disabled. It regenerated gate.csv, decisions.csv, coverage.csv and winter.csv, all hash-identical. Band 4 decisions range 1.0534–1.0618 aperture and 1.0511–1.0614 PSF, all crossing 1.04.
- **README numbers verified:**
  - 76 matched stars, none with a raw ratio as large as the target's (n_over=0).
  - 99% intervals 1.0506–1.0614 / 1.0488–1.0642.
  - D5 gate 4–7 false triggers, 54–59 recoveries (fail).
  - D2 only the quad paths pass (3/66).
  - leave.csv: 112 trials, 64 eligible, minimum ≥1.044.
  - static.csv range 0.9974–1.0077.
- **Not rerunnable:** fixed.py (excluded ckp00_4500.fits), compare.py (excluded first_field.csv), and stamp extraction (excluded field.npz).
- **Caveats:**
  - The held-out frames come from the same visits, minutes apart, and share calibration. This is a repeat across readouts, not a new epoch, and the README is clear about that.
  - The title "looks dimmer near 3.4 μm" refers to summer 2026 relative to summer 2025, a field-calibrated ~5–6% effect that could still be a colour-dependent calibration error.
  - The opposite-direction W2 claim is explicitly unverified.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af
- `field.npz`: array over limit 25098814 3a403f72c9a05d27020299b4e9fe4cf23958bb1dcb25aa4eb90f75a422846b6c
- `first4_field.csv`: over 500 KB 2812400 a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d
- `first_field.csv`: over 500 KB 1425608 7f5a403d29c5e774ad4336657e9d691795bf059acc1e46564207f4571e2a2486

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `field.csv` (2770672 bytes) sha256 40bbd9bf4df94ed149cb06c60e0eec9a8029b1b8cf56f0f38abecc35c858b148
* `lab.npz` (2300497 bytes) sha256 90d90a5b767852e2b5e2b19d165bf29c2e4b9ea01efcf73d76f754e74deb7076

`SHA256SUMS`: 6 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
