# Referee record: lifev3

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Do ASAS-SN Sky Patrol V3 visits show dimming at the W2n (2016) and G03 dates?
* Headline: Single visits 15–21 mmag fainter at W2n/G03 2016/2022 vs ~8.5–12 mmag model; field stars and date controls show this is not significant; a lead for follow-up only, not a detection
* Numbers rerun: None possible: `test.py`/`pairs.py`/`verify.py` need `../private` (ASAS-SN CSVs, TESS FITS). Every scorecard and referee number checked against `main.csv`, `pair.csv`, `joint.csv`, `scramble.csv`, `maui.csv`
* Referee notes: Not reproducible here. The "lead" was followed up in lifeg03 and did not repeat

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
