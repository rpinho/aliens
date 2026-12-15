# Referee record: timed_radio

**Verdict: PASS-WITH-NOTES**

## Referee notes (blind run)

- Question: Did a target-name search miss the published Franz et al. and KOI observations in the archive?
- Headline: No alias hit. Only the positive control (TIC459942762, +18 s) matched. TIC241076290's nearest product is 5,601 s away on another target.
- Numbers rerun: `verify.py` ran from inside the folder. It gives 4096/0/0/0 gates and rows matching `summary.csv` (192 files and 5601 s; 138 files and 18 s; empty lists for the other four).
- Notes: The check depends on a time snapshot of the archive. The README says empty results for 2011 are weak and the 300 s tolerance was chosen after inspecting the times. The KOI and two other dates are inherited, not re-extracted. Only an empty-search result is claimed.

## Excluded from staging

- `.gitignore` (13 bytes, SHA256 `32dae3052f331ee34d628ef535709b301259a45df7c7522c4d35dcf49873f00b`): housekeeping file.

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.gitignore. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
