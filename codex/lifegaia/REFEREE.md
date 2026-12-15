# Referee record: lifegaia

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Could Gaia (DR4 catalog + scan law) distinguish five proposed orbital periods for Tabby's Star (KIC 8462852)?
* Headline: Archived pair is the distant neighbour (~874 au); companion unresolved/untested; no NSS orbit/acceleration entries; simulations show periods are ambiguous
* Numbers rerun: match.py -> match.txt identical (RUWE controls 14/32, 53/128, 209/555; pair 1950.12 mas = 873.78 au); cadence.py -> forecast.txt identical (82/98/114 passes); stress.py -> stress.txt identical (e.g. 98 visits, 50.4 uas: 4096 any / 3046 correct / 9 with >=9 advantage; 60 uas shared: 1895 / 1065)
* Referee notes: Reran with a stub `requests` module in $TMPDIR because the package is absent here (scripts used cached CSVs; no network). Absence of Gaia NSS entries is NOT evidence against a companion, and README says so. forecast.txt's "fit amplitude 0.0 / delta chi2 0" lines are placeholders, not measurements (disclosed). Epoch astrometry never retrieved (DataLink HTTP 500), so no real test of motion; scan-law passes are approximate. RUWE control chosen after reading catalog. "Optimistic scenario" error calibration is disclosed. No alien claim. DR4 queries cannot be re-verified offline (only the saved CSVs).

## Staging

Nothing was excluded.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
