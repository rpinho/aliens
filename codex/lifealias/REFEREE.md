# Referee record: lifealias

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Could AAVSO have detected a 1.1%, 21 h transit in the G08 window (Oct 2026), and are there 2016/2023 data?
* Headline: No 2016/2023 envelope rows; 6 Oct 2026 rows in 2 visits; best score 0.796 vs threshold 2.548; mean recovery 16.55%; no detection or exclusion
* Numbers rerun: `fit.py`: `result.txt` and `period.csv` identical. Row counts of all input CSVs match `raw.txt`
* Referee notes: `verify.py` needs raw HTML (absent). One cycle only; 4 sign assignments

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `verify.py.bak`: type excluded (.bak) 614 844c5297defd7472a030067569f309393d0ed89f1b8d7bf7c5636014e1c3c9ae

Kept out for data terms (individual AAVSO measurements; Codex's README asks not to redistribute them; get them from the AAVSO International Database):

* `base23.csv` (498 bytes) sha256 89e579c4d6d3e61646d8d4ffe4cc99120869635bcc94c900f45d28a59b981053
* `c-1.csv` (42 bytes) sha256 b1c16cbfd16fe432f3940c47519554e9e54041473543da66cbdc1bfbe00e57d8
* `c1.csv` (118 bytes) sha256 a0c4088c7d83ba36236511c5f92e628ff3dc073996c1e5b3183cf2eefd39b345
* `check-1.csv` (194 bytes) sha256 dfbd7d90b6151529ec414f344045a580d64ef651d83f4004fb9b407b1dc0fe5f
* `check1.csv` (42 bytes) sha256 b1c16cbfd16fe432f3940c47519554e9e54041473543da66cbdc1bfbe00e57d8
* `photo.csv` (21586 bytes) sha256 711f7adfcdaccc3998bb7c526dd1539dd94a5c7046da7c4fa1df047940fd81e6

`SHA256SUMS`: 6 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
