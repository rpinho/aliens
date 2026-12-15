# Referee report: ir_cohorts

**Verdict: PASS-WITH-NOTES**

**Question.** Does the Hestia-2 W2 proper-motion-following trend survive dropping the 2010, 2014 or all pre-2021 visits (16 variants)?

**Headline.** Dropping 2014 gives a similar trend (102.51 / 101.65 mas/yr vs 104.31 expected, 65 controls all <26.08 error); dropping 2010 fails the control-precision rule; late-only (2021–24) fails in all four variants; 5 of 16 variants qualified

**Numbers rerun.** `python3 -B cohort.py` (0.1 s) regenerates gates.csv and results.csv byte-identically. Confirmed: gauss all 103.15, omit2014 LS 102.51, moment omit2014 LS 101.65, moment all LS 102.62 / median 103.74; passed = 5; omit2010 LS misses 1/65 each; late misses 17/19/22/23 of 49; synthetic recovery 4096/4096 full/half/reversed; shuffled dates cross 3/4 speed 122 and 236 of 4096.

**Referee notes.** Honest and numbers hold. Notes: (a) exploratory – comparison stars were selected using the full baseline, and the target set is the same as ir_late; (b) the "similar result" for omit-2014 applies to least-squares only: both median-of-pairs variants fail the gate there (4 misses of 65, worst 99–110 mas/yr) – README does not say this; (c) the only surviving cohorts overlap the full-span data so they are not independent evidence; (d) late-only has no target result at all, so it neither supports nor contradicts motion; (e) parallax, blends, shared scan calibration not tested. Does not locate the source of the IR light.

## What was excluded from staging and why

Nothing: every file in Codex's bundle was staged.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
