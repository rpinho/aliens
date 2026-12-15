# Referee record: lifehrep

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Do two skipped D3 frames near the leverage point preserve the D6/D3 tension with a slow-dust model?
* Headline: Both new frames together give L-bounds 0.34–0.72 > 0.25 under all four tolerance and extraction settings; the original frame alone was method-dependent
* Numbers rerun: Local gate (control.csv, gate.txt=False) and target contrast (contrast.csv) recomputed via driver from controls.csv/candidate.csv: identical
* Referee notes: LP bounds (models.csv, single.csv) cannot be rerun because pass/*.xml filter curves were excluded; I checked them against the README only. The revised gate was frozen after the first gate failed (documented). The cap L=0.25 has no physical basis (README says so)

## Referee detail

- **Question:** do the two D3 frames skipped by the every-other-frame retrieval (±129 s around the leverage frame) keep the infrared–optical tension with a slowly varying dust model?
- **Rerun:** a driver (`_scratch_B/rep_drv.py`) ran `blind.calibrate()` and `inspect_target.main()` from controls.csv and candidate.csv with extraction disabled. control.csv (including the failed local gate: frame 4 aperture 1/22, 4.66%), gate.txt=False and contrast.csv (2.76/3.07, 2.87/2.88, 2.94/3.00 local; 3.04/3.27, 3.16/3.09 outer) reproduce exactly.
- **README tables match models.csv and single.csv:**
  - Original-only aperture 1.25: 0.535–0.567.
  - Both new: 0.606–0.638 aperture and 0.690–0.723 profile at 1.25; 0.343–0.375 and 0.455–0.487 at 1.30.
  - Frame-2 aperture at 1.30: 0.201–0.230, which permits L=0.25 as stated.
  - Minimum g 14.932/15.249/15.459 vs observed 14.350.
- **Not rerunnable:** the LP itself, replace.py and bridgecheck.py (pass/*.xml excluded); checked.py and localtest.py (FITS).
- **Caveats:**
  - The joint aperture+PSF gate on a far field was adopted after the local aperture gate failed (NEWFIELD.md). The target was not opened in between.
  - The "2× recovery" test multiplies held-out ratios, so it validates the classifier, not the absolute calibration (stated).
  - The local and outer normalisations differ by ~10%.
  - L=0.25 is illustrative.
  - All three D3 frames come from one 4-minute visit, so a shared D3/D6 calibration error cannot be excluded (stated).

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `field.csv`: over 500 KB 1425608 7f5a403d29c5e774ad4336657e9d691795bf059acc1e46564207f4571e2a2486
- `larger.csv`: over 500 KB 1506460 b6f4d5a5941a93696d5e5a5e9594a5ba51a33c4e1005325a649a5211a6239b7c
- `long_field.csv`: over 500 KB 2812400 a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d
- `validation.csv`: over 500 KB 653069 dd7e62823e3a15683c0f487c60dd66392e55215c291e552e9031dab3bebaee59
- `pass/SDSS.g.xml`: type excluded (.xml) 14873 ea4dc3871f0c5dcd9ef276fcebe5e9bca6abd80cdb18abf055bba207a92fc119
- `pass/ZTF.g.xml`: type excluded (.xml) 207388 93f3058382cab11609579f999178a527916a9f63f8be01dbca9ff1e46a9c0100
- `pass/ZTF.r.xml`: type excluded (.xml) 317585 754e2be11327a57dc7c3b04b264fad2209b31e3e2e6fff9789f9459836c13380
- `pass/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `pass/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `controls.npz` (2138198 bytes) sha256 c1d3d99eccbb035b66433c64a5126d673f88a84703de8ea122c700424516810d
* `validation.npz` (9140472 bytes) sha256 8807f8664c488df13c28f8d3cbda26094706d0edf529e7cdd417e7d6565042d5

`SHA256SUMS`: 11 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
