# Referee report: infraredlong

**Verdict: PASS-WITH-NOTES**

**Question.** Is the 12/22 µm WISE light of Hestia-2 (Gaia DR3 5628404318169472) centred on the star's 2010 position, or on a nearby fixed background source?

**Headline.** 12 µm centroid is 0.052″ from Gaia@2010.21 (30 of 34 controls larger); 22 µm weakly constrained; JWST/MIRI follow-up would separate co-moving vs stationary (1.70″ apart in 2027); no evidence for technology

**Numbers rerun.** SHA256SUMS OK; `inject.py` and `projection.py` run (<10 s). Reproduced 0.05187″ (N=34, 30 larger), 0.0723″ vs W1 (N=58), 22 µm 0.152″ (N=11), p95 0.2866/1.9056″, injection counts 192/143/17/0/0 of 200 and 122/200 at half flux 0.5″, shift 1.7512″, 1.7047″ separation. All match REPORT.md.

**Referee notes.** (1) The 0.052″ is an observed centroid offset, not a precision; the report says so. (2) 22 µm evidence is explicitly weak (11 controls, all much redder; p95 = max). (3) Injection test was designed post hoc, reuses fields, assumes a point source; a close (<~0.5″) blend is not excluded. (4) Archive-coverage claims (no JWST/Spitzer/AKARI) are from live queries on 13 Dec 2026; the saved CSVs are near-empty so they cannot be rechecked offline. (5) `fetch.py`/`cut.py` need the network and were not run; analysis starts from the saved `pixels.npz`.

## What was excluded from staging and why

Nothing: every file in Codex's bundle was staged.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
