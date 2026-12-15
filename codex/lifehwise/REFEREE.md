# Referee record: lifehwise

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Can one fixed star + steady cool + variable warm blackbody fit 26 years of photometry?
* Headline: Yes: 62 (Tw,Tc) pairs at strict tolerances (960–1030 K / 190–280 K); warm+cold = 14.1% of stellar power now
* Numbers rerun: No script can run (all import template.py, which needs the excluded vega.fits, ckp00_4500.fits, pass/*.xml). Every README number checked against solutions/limits/ranges/energy/residuals/area CSVs: all match
* Referee notes: The existence claim rests on verify.py/fixedcheck.py, which cannot be rerun here. The word "conventional" in the title goes beyond the text: the model needs ~14% of stellar luminosity reprocessed and has no established physical origin

## Referee detail

- **Question:** can a fixed 4500 K photosphere, a steady cool blackbody and a single warm blackbody with variable amplitude (or variable temperature) fit Ks, WISE, NEOWISE, SPHEREx and ZTF under stated tolerances?
- **Rerun:** not possible, because template.py loads the excluded vega.fits, ckp00_4500.fits and pass/*.xml at import.
- **Checked from result CSVs:**
  - 62 solutions at tol 0.05 (960–1030 K / 190–280 K), 461 at 0.10 (9 at 1150 K); ±0.05 W1 shifts give 850–930 / 1080–1140 K.
  - Over-last ≥1.385 (1.2839 at 0.10); over-peak 0.938.
  - Energy 11.47–16.74%; nominal 14.12% vs 6.20%.
  - Residual maxima per data set: Ks 0.005, unWISE 0.0445, NEOWISE 0.0418, cryo W1/W2 0.0306, W3 0.0435, W4 0.0627, ZTF 0.0894, AllWISE W1 0.0764.
  - ranges.csv envelopes 16.4–22.2 / 11.9–18.0 / 12.0–16.8 / 10.6–15.0 mJy.
  - Solver tests (8192/0/75 and 8192/0/0).
- **Caveats:**
  - The headline is an existence proof from a fitted family that cannot be rerun here.
  - "Conventional" in the title should be read as "simple thermal-component model". The model needs ~14% of stellar power in reprocessed emission, has no geometry or energy source, and the README itself says no physical origin is established.
  - The W1 calibration (±0.05 mag) moves the allowed temperatures substantially.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af
- `vega.fits`: type excluded (.fits) 288000 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa
- `pass/Ks.xml`: type excluded (.xml) 13567 ac4009af55a5dabbebfc04a40440075d41c36aceb78da3f240a314b8998ec7ac
- `pass/SDSS.g.xml`: type excluded (.xml) 14873 ea4dc3871f0c5dcd9ef276fcebe5e9bca6abd80cdb18abf055bba207a92fc119
- `pass/ZTF.g.xml`: type excluded (.xml) 207388 93f3058382cab11609579f999178a527916a9f63f8be01dbca9ff1e46a9c0100
- `pass/ZTF.r.xml`: type excluded (.xml) 317585 754e2be11327a57dc7c3b04b264fad2209b31e3e2e6fff9789f9459836c13380
- `pass/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `pass/i.xml`: type excluded (.xml) 20656 83f5ef8082c692964fbd0deca27a81d634b2e93d023ab2f2d7abcc672eebb66d
- `pass/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c
- `pass/z.xml`: type excluded (.xml) 19603 ec90e31ed4c0f9bd0454823444a61bff2893599dc050914fc7c4d92c6187d6be

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `lab.npz` (2300497 bytes) sha256 90d90a5b767852e2b5e2b19d165bf29c2e4b9ea01efcf73d76f754e74deb7076

`SHA256SUMS`: 11 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
