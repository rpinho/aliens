# Referee report: ir_position_controls

**Verdict: PASS-WITH-NOTES**

**Question.** In a synthetic 17-visit, two-band photocentre model, can a flux-linked centroid test (C) or stationary-drift test (Y) detect an offset/blended source, and what precision is needed?

**Headline.** Conditional synthetic result: detectable offsets warn of blending, but absence of an offset says little about co-motion at 50 mas precision (C at 0″: 0.95%; at 1″: 75.6%); ~10 mas is the largest tested error with ≥80% power at midpoint crossing; C passes the restricted screen but fails the physical-origin gate; Y fails power; no source identity

**Numbers rerun.** Full rerun (sequential, ~10 s total): tests.cpp passes; pos (seeds 1409, 4783, 8209), referee (9631, 12421, 16229) and referee.py regenerate results/by_seed.csv, referee_by_seed.csv, pooled.csv, referee.csv, decision.txt and referee_decision.txt BYTE-IDENTICAL to shipped. Confirmed: C 65/29,913 shuffled (0.217%, Wilson 0.171–0.277%), 2/29,914 co-located, C screen=True origin=False, Y stationary exclusion=False (co-located power lower 0.064).

**Referee notes.** Entirely synthetic ("no real targets"), with idealised exactly-known stellar track, no parallax. Rules were changed after the first design (A,B) failed shuffled-moment gates (12,392/29,922 and 794 false flags) – disclosed, and C is labelled exploratory. Detection fractions are conditional on passing the match and red cuts and can overstate completeness (1.5″ match: 28,926/30,000 flags). Identifiability counterexamples (two stationary sources reproduce co-motion; shared flux-linked 100 mas bias fools C in 80.5%) mean a "non-detection" or a "detection" cannot be read as source identification. Wording is appropriately limited.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `.gitignore` | 7 | `181314065df2f2fdaf920b1a8b5311daa216a2d6489a06ada5b49cc514d89417` | VCS/OS metadata |

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
