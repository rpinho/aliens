# Referee record: lifeperiod

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Can the paper's five candidate repeat windows for KIC 8462852 be reconstructed/timed, and what do Kepler/TESS/LCO archives constrain?
* Headline: Conditional on the fourth period, search centred Jan 15 2027 23:05 UTC (contact envelope Jan 15 12:06 - Jan 16 10:03); published windows not reconstructible from gap geometry alone; table-date inconsistencies; no repeat/artificial origin
* Numbers rerun: Scratch copy, full compact replay: SHA256SUMS all OK; epoch, gaps, independent, alias, empirical, challenge, evaluate (needed stub `requests`), rv, check all run; gaps/empirical/challenge/evaluate/rv .txt identical and every CSV identical. epoch.csv W4 centre 2027-01-15T23:04:36, contacts 12:05:47-10:03:25; W5 contacts Feb 27 19:46 - Mar 2 16:58; rv.txt W3 cost 26.42
* Referee notes: extract.py (re-extraction from raw Kepler/TESS) not run - raw data absent. Coverage-interval counts (15/12/9 ... 23/22/14) and the 99.1%/99.0%/3.3% recoveries come from shipped CSV/TXT that regenerate identically; I did not re-derive each table cell. README concedes the "conservative envelope" has no formal coverage probability and that strict-mask recovery (3.3%) is unstable - fine. The discrepancies it reports in the paper's date columns are judgments about a third-party table and could not be checked without paper.pdf (not shipped). RV improvements are explicitly "not significances". No alien claim.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `masks.npz` (40,575 bytes): second binary array (one .npz/.npy per study). SHA256 fe7badab114ced7596ae6e9a1a4894f36e214b2f21967b616d2a1b8656de54ee

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `masks.npz` | 40575 | fe7badab114ced7596ae6e9a1a4894f36e214b2f21967b616d2a1b8656de54ee | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
