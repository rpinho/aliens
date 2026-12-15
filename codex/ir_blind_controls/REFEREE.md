# Referee report: ir_blind_controls

**Verdict: PASS-WITH-NOTES**

**Question.** In a synthetic two-band (3.4/4.6 µm, 48 epochs) test, can a frozen covariance-projection classifier (A) or sign classifier (B) identify red (dust-like) variability and its origin?

**Headline.** A passes the colour screen (max control upper 0.0189%, min injection lower 99.987%); both fail the origin gate; "do not infer dust, association with the star, or an artificial source"

**Numbers rerun.** Rebuilt check.cpp (checks pass), test_ir (A, seed 1103 in 0.4 s: all 34 scenario counts identical to by_seed.csv), referee.cpp (referee.csv byte-identical), judge.py (pooled.csv and decision.txt identical; A screen=True origin=False, B screen=False origin=False). The full 6-process run.sh was not run (only one seed/model rerun).

**Referee notes.** Purely synthetic: no real target; wording is conservative and states the origin gate failed. Caveats: designer sees generator/labels (no independent custodian); picking A over B on one suite is model selection; the screen is conditional on correct, time-independent noise covariance (referee attacks: reversed statistic at ρ=0.999, repeated noise draws 2,363/30,000 false passes, wrong units 12,579/30,000); four aligned glitches and a shared systematic still fool A; source location is unidentifiable by construction. Wilson limits are pointwise, generator-conditional. "Screen passed" must not be read as a detection rate.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `.gitignore` | 20 | `c7cd0fc55d4b88bc4ed87b1cdc33670d9046174ab762188a0f2ce10290bb56e0` | VCS/OS metadata |

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
