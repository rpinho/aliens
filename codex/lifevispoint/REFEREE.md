# Referee record: lifevispoint

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Can ESO metadata tie VISIR detector pixels to absolute sky positions?
* Headline: No: no acquisition image; guide-corrected hold-out misses all >0.5″ (RMS 0.966″)
* Numbers rerun: Hold-out arithmetic recomputed from beams.csv + offsets in result.txt: all RMS/miss values reproduce to 1e-4; the guide-permutation ranking reproduces
* Referee notes: The archive-query and Gaia-match parts need the excluded raw/ (TAP JSON, headers) and cannot be checked here. This is a negative (null) result, so the risk of overclaiming is low

## Referee detail

- **Question:** can archive metadata (acquisition images, guide star) tie VISIR detector pixels to absolute sky coordinates?
- **Rerun:** check.py needs the excluded raw/ (TAP responses, FITS headers). Using beams.csv and the per-block offsets printed in result.txt, I recomputed every hold-out error and RMS: fixed 1.1765, guide 1.067, command 1.0832, Gaia command 1.0964, guide+command 0.9664 (0.6326/0.7663/1.347), guide+Gaia 0.9693, wrong sign 1.2983. The six-permutation RMS list also matches (true assignment first, competitor 0.993), agreeing to ≤1e-4.
- **Caveats:**
  - The archive-search counts (109/96/438/167, 38 MoveToPixel controls) and the Gaia matches cannot be checked without raw/.
  - The test uses only three standards that had been seen before (stated).
  - It is a null result, and its wording ("no absolute sky association is warranted") matches the evidence.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `raw/`: excluded dir (vendored/cache/git/raw)  
- `.replay/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 22 f8ed879e60a0ebb3dc978e8912c75f0fd39a07c218371da981256378c5aca7fd

`SHA256SUMS`: 74 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
