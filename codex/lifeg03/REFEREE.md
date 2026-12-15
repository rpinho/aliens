# Referee record: lifeg03

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does the G03 (1,119 d alias) repeat show up in LCO/AAVSO/ZTF/BAA data on 2016-08-10 and 2022-09-27?
* Headline: LCO two-site median −1.13 mmag vs +11.64 predicted; AAVSO joint score −0.77 vs 2.25 (21.3% recovery); no repeat; formal exclusion fails
* Numbers rerun: `metric.py`, `pair.py`, `verify.py`, `shape.py`, `chroma.py` from `ap.npz`: all 7 output tables byte-identical to SHA256SUMS. Every README LCO number checked against them
* Referee notes: `pack.py` (FITS) and `av.py` (AAVSO private) not rerunnable. "Argue against the alias" is slightly stronger than the calibration supports

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `ap.npz` (5699054 bytes) sha256 67789e028eb8490da763c67290e8d08e6efef3e9be5bdb53599bc9a84eb533cb

`SHA256SUMS`: 1 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
