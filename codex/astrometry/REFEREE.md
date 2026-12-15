# Referee report: astrometry

**Verdict: PASS-WITH-NOTES**

- Question: Do Gaia DR2/DR3 data support a foreground star at the two DESI candidate oxygen-line positions?
- Headline: Target 1 (Gaia 2537…992): position-only, star score 0.996. Target 2 (4419…544): parallax 2.44±1.18 mas, PM −3.67±1.67/+1.08±1.82; χ²=11.88 (3 dof, tail 0.0078), PM-only 4.85 (2 dof, 0.088). "Worth following up"; explicitly not a star probability and not locating the line emitter.
- Numbers rerun: `check.py` run offline: same-ID DR2→DR3 offsets 0.0015″ and 0.0033″ (<0.01″ assert passes); χ² 11.877 / tail 0.00782; 4.852 / 0.0884. All match the report.
- Referee notes: (1) The individual components are only 2.07σ (parallax), 2.20σ (pmra) and 0.59σ (pmdec), with no zero-point/blend correction (stated). (2) The 0.0078 tail is nominal and post hoc (two targets, no trials accounting). (3) Gaia IDs "from imaging" and the Legacy Survey reference-ID match are not reproducible here (no input file). (4) The Gaia queries are only checkable by URL, with no network. (5) Line origin is not addressed (stated).

## What was staged and excluded

Staged 8 files. Absolute local paths: none found; no scrubbing edits were needed.

Nothing was excluded.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
