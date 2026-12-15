# Referee record: lifejuly

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Did AAVSO/ASAS-SN observations on 2022-07-04 test the W2 narrow (1035.11 d) period?
* Headline: One 3-colour DUBF visit; score −0.18 vs 2.33; 4.14% recovery; the 24 h variant reaching 3.11 is a late HBB visit and is explained away; no exclusion or detection
* Numbers rerun: None possible: every script reads `../private` (AAVSO pages, Sky Patrol CSV, TESS FITS). All README numbers checked against `power.csv`, `control.csv`, `egress.csv`, `coverage.csv`
* Referee notes: One ambiguous sentence (9.64% recovery). Fully dependent on unstaged private inputs

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
