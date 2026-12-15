# Referee report: ir_nod3

**Verdict: PASS-WITH-NOTES**

**Question.** Does Hestia-2's long-wavelength (detectors 4–6) excess in D5/D4 and D6/D4, relative to field stars, still appear when every D3 (shortest-wavelength) flux is left out?

**Headline.** Yes. D5/D4 is 1.635 (PSF fit) and 1.654 (aperture), and D6/D4 is 2.109 and 2.105, against 96 comparison stars. All 24 season, temperature, estimator and reference-group combinations exceed both thresholds (1.3 and 1.6). A dim D3 alone cannot create the excess. No physical interpretation or alien claim is made.

**Numbers rerun.** `stress.py` (0.2 s) regenerated `gates.csv` and `results.csv` byte-identical to the shipped files. The printed wavelength windows match the README (2.543–3.602, 3.866–4.333 and 4.476–4.922 µm). README numbers match: 1.635/1.654, 2.109/2.105, 8-neighbour ranges 1.614–1.641 and 2.156–2.176, 0/96 field controls crossing both thresholds, 0 false flags in 4,096 noise and shuffle draws, and minimum injection recovery 4,094/4,096.

**Referee notes.** (1) Only `field.csv` and `object.csv` are used. They are copied from `ir_broad`, which is outside this review, so the inputs are not traced. (2) The README calls the check post-hoc and says it shares frames and sample selection with the broad analysis. D3 may have influenced which sources were selected, and the claim is limited to the D5/D4 and D6/D4 ratios. (3) The README says this survives removing D3. It does not show the excess is real or astrophysical: a factor-of-two D4 suppression or a red unresolved neighbour would produce the same ratios, and stellar BP−RP is an imperfect match for spectral structure and extinction. (4) The ratios drop to 1.48–1.54 for D5/D4 and 1.88–2.04 for D6/D4 in season 1, but stay above the cuts. The temperature variants are only a normalization. (5) "Three seasons" in the README is loose. There are four season groups (pooled plus three), and 24 combinations is correct. (6) The injection and null trials resample the same 96 controls, so they are not independent field trials.

## Amendment 1 restage

The first blind pass gave **FAIL (cannot be rerun here)**: `stress.py` aborts: `field.csv` (peer-star photometry) is not in the folder; README says the five inputs are "copied from the adjacent ir_broad directory", but ir_broad does not contain field.csv either. Not regenerated. From shipped files only: results.csv has 24 rows, all pass_both=1, 4500 K season-0 values 1.6348/2.1089 (PSF), 1.6539/2.1054 (aperture), 8-nearest 1.614–1.641 and 2.156–2.176, max control 1.12/1.13 (<1.3); gates.csv recovery 4096/4096 (4094 least); these agree with README. Cross-check with ir_broad holdout ratios: 2.317/1.420 = 1.63, 3.022/1.420 = 2.13.

That failure was caused only by staging leaving out a file the claim rests on, so `field.csv` was restaged from Codex's bundle (one result file, under 5 MB; study under the 10 MB cap) and the study was refereed blind again, once. The verdict above is from that second pass.

## What was excluded from staging and why

Nothing: every file in Codex's bundle was staged.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
