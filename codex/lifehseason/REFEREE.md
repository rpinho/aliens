# Referee record: lifehseason

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does the red D6/D3 colour persist in summer 2025 and 2026, and does a ZTF i point challenge a slow dust model?
* Headline: D6/D3 relative to field 2.81/2.87 (2025) and 2.96/2.92 (2026); at ×1.25 no slow solution reaches observed i=13.083
* Numbers rerun: IR gate (ircheck.csv) and signal.csv recomputed via driver from controls.csv/candidate.csv: identical
* Referee notes: LP, projection and verify stages cannot be rerun (pass/*.xml excluded). The README table quotes projection.csv (242/250/266/277 shapes), whereas models.csv/analytic.csv count 250/254/277/279 shapes on a different pre-filter. "1.64×" is 1.649 (rounds to 1.65). The speed cap is illustrative

## Referee detail

- **Question:** does the very red D6/D3 colour persist in new summer frames, and does a near-simultaneous ZTF i point rule out slow models?
- **Rerun:** a driver (`_scratch_B/season_drv.py`) ran `blind.gate()` and `unmask.py` with extraction disabled. ircheck.csv (N=37/60, 0 false, 100% recovery) and signal.csv (2.81/2.87, 2.96/2.92) are identical.
- **README table matches projection.csv (mode = full):** 242/250/266/277 shapes, i bounds 13.5028/13.6253/13.0913/13.2072, ok10/ok25 0/0, 0/0, 10/43, 0/14. Further checks:
  - Dropping the new frames leaves the bounds unchanged; dropping the cluster admits 25 and 91.
  - The LP verdicts in models.csv agree.
  - measure.csv gives i=13.083 with shifts +0.029 and −0.005.
- **Not rerunnable:** season, solve, verify and projection (pass/*.xml excluded).
- **Caveats:**
  - The "feasible shapes" counts in the README come from the projection method. The LP table (models.csv) uses a different pre-filter with 250/254/277/279 shapes.
  - "1.64×" should read 1.65×.
  - The conclusion depends on the illustrative cap of 0.25 per day, on blackbody+Gordon shapes, and on one i point. The README states all three.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 19 b1579782d4688cf29490f5e927c5f3ddd5bc9b9bba30b4f7db88b7fa6c2cdc0d
- `ztf_exposure.out`: type excluded (.out) 77518 778751bf8cdc16d9d44d3cbd36ce3bf357f24cf51176bd7535f5d249b4ab0443
- `pass/SDSS.g.xml`: type excluded (.xml) 14873 ea4dc3871f0c5dcd9ef276fcebe5e9bca6abd80cdb18abf055bba207a92fc119
- `pass/ZTF.g.xml`: type excluded (.xml) 207388 93f3058382cab11609579f999178a527916a9f63f8be01dbca9ff1e46a9c0100
- `pass/ZTF.r.xml`: type excluded (.xml) 317585 754e2be11327a57dc7c3b04b264fad2209b31e3e2e6fff9789f9459836c13380
- `pass/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `pass/i.xml`: type excluded (.xml) 20656 83f5ef8082c692964fbd0deca27a81d634b2e93d023ab2f2d7abcc672eebb66d
- `pass/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c
- `pass/z.xml`: type excluded (.xml) 19603 ec90e31ed4c0f9bd0454823444a61bff2893599dc050914fc7c4d92c6187d6be

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `controls.npz` (4081903 bytes) sha256 c0f6091f7e779fd0aa74b69d3e8c8079f695cd11f560a8040201ec49ba116b59

`SHA256SUMS`: 8 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
