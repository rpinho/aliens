# Referee report: infraredmotion

**Verdict: PASS-WITH-NOTES**

**Question.** Does the 4.6 µm (W2) centroid of Hestia-2 (Gaia DR3 5628404318169472) move with the Gaia star, or at about half that speed as a stationary background source carrying half the light would require?

**Headline.** W2 moved 1.12″ against Gaia's predicted 1.10″ over 10.5 yr (101.9% of Gaia). A half-light stationary source is a poor fit. Warm dust is still plausible, and the report says it adds no evidence for technology.

**Numbers rerun.** `replay.py` took 0.5 s and all its asserts passed. SHA256SUMS all OK. Checked against the CSVs: W2 fraction 1.0190 and W1 1.0316; along-track +1.98 and cross-track +0.63 mas/yr; along95 9.76; half-light gap 54.1; matched 101.3%, same-tile 101.4%, late 103.0%, directions 104.5% and 100.3%; endpoint pairs 1.097/1.043 and 1.019/1.039″; blend slopes 2.04, 54.19, 51.78, 53.01 with max control slope 13.68 and 16.95; 130 controls. All match the REPORT.

**Referee notes.** (1) Only the replay from the shipped CSVs was run. `fetch.sh` and `extract.py` need the network and were not run, so the selection from the raw catalog is unchecked. (2) The target was chosen after earlier results were seen. Controls are not colour-matched: the target's W1−W2 difference is 0.35 mag against a control maximum of 0.16. (3) Only the combined W2 centroid was tested. The report says it says nothing about the 12 and 22 µm excess. It excludes a large fixed contaminant at W2 but not a small or differently varying one. (4) Under the comoving model, 75 of 128 controls have a slope at least as large as the target's. That is consistent with "no detectable offset", but the data do not constrain the dust fraction.

## Amendment 1 restage

The first blind pass gave **FAIL (cannot be rerun here)**: `shasum -c SHA256SUMS` passes for the files it lists, but `replay.py` aborts with FileNotFoundError: `unwise.csv` (the 11,215-row primary input, linked in REPORT.md) is not in the folder and is not in SHA256SUMS. Not rerun. Cross-checked only the saved outputs: motion.csv (W2 fraction 1.0190, W1 1.0316, along95 9.757, half_gap 54.14), pairs.csv (1.0965/1.0431 mas·yr-free ″ and 1.0187/1.0389) and blends.csv agree with the REPORT.md tables; internally consistent.

That failure was caused only by staging leaving out a file the claim rests on, so `unwise.csv` was restaged from Codex's bundle (one result file, under 5 MB; study under the 10 MB cap) and the study was refereed blind again, once. The verdict above is from that second pass.

## What was excluded from staging and why

Nothing: every file in Codex's bundle was staged.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
