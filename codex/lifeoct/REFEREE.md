# Referee record: lifeoct

**Verdict: PASS** (blind clean-room referee, appeal round 2026-12-15)

* Question: Was the AAVSO Oct 2026 sample able to detect or exclude the W3 transit?
* Headline: Best score 1.289 vs global 3.196; exposure overlaps 230/241 centres but mean recovery only 5%; no 95% exclusion survives robustness checks
* Numbers rerun: `test.py`, `blocks.py`, `exclusion.py`: outputs identical to `result.txt`, `blocks.txt`, `exclusion.txt`; SHA256SUMS all OK
* Referee notes: `verify.py` (raw HTML) not rerun. Caveats already in the README

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Kept out for data terms (individual AAVSO measurements; Codex's README asks not to redistribute them; get them from the AAVSO International Database):

* `photo.csv` (21586 bytes) sha256 711f7adfcdaccc3998bb7c526dd1539dd94a5c7046da7c4fa1df047940fd81e6

`SHA256SUMS`: 1 lines removed for files not published here, 1 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
