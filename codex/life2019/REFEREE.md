# Referee record: life2019

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Do AAVSO data independently show the 2019 Sep 3–4 TESS dip?
* Headline: One CIVA run dominates; the star looked 9.5 mmag (R) and 16 mmag (V) fainter than baseline; matched-filter score 2.31 is below the 2.326 one-sided 1% cut; no second observer; no evidence for life
* Numbers rerun: `check.py`, `assemble.py`, `fit.py`, `challenge.py`: byte-identical (`merged.csv`, `fit.txt`, `challenge.txt`; `event.csv` matches SHA256SUMS once CRs restored). Baseline half of `track.py`: R 9.5/9.0–10.0/11.0/7.5, V 16/16/16/14/17, identical
* Referee notes: TESS shape test (`track.py` second half) cannot run: `tess15.fits` was excluded. Evidence is one observer, below the pre-set gate

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 34 27648a4b449f9d3fe294db3336d21cf0609557a2c1501387e87c7edbbab24d68
- `tess15.fits`: type excluded (.fits) 1906560 f80cc148ebaffccf30e0b9e23121eb363357b95248b2f8154695864c88eb4479

Kept out for data terms (individual AAVSO measurements; Codex's README asks not to redistribute them; get them from the AAVSO International Database):

* `central.csv` (25253 bytes) sha256 1ae039fe750ce5472f6aaa9cf428fbd09e514af62a0405425eb3e20a7fd7d76e
* `merged.csv` (49656 bytes) sha256 70c9d6361c8f02fa1a63b5e5818bcbc53c6c9c5118e7051a524133ecdbe0c0bd
* `photo.csv` (25253 bytes) sha256 1ae039fe750ce5472f6aaa9cf428fbd09e514af62a0405425eb3e20a7fd7d76e
* `targeted.csv` (24445 bytes) sha256 1f2a88baba93028da63ec80a6e449615c6b6720234bd2c3ce6d84d337d2a1529

`SHA256SUMS`: 4 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
