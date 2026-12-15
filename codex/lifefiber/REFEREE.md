# Referee report: lifefiber

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

**Question.** Can the two DESI visits of target 39627794556128565 localise the 8378 Å emission line to the primary source versus its neighbour, and do the extra predicted lines (Hδ, [Ne III], Hε, H8) support the z≈0.6728 emission-line-galaxy reading?

**Headline.** No: at the observed brightness the correct position is picked only 53–59% of the time; additional Balmer/[Ne III] lines are non-detections that are uninformative (power ≈0.88σ expected); an ordinary emission-line galaxy remains plausible; nothing establishes an artificial signal; no HST/JWST coverage found

**Numbers rerun.** `lines.py`, `source.py`, `power.py` abort: FileNotFoundError for desi/epochs.npz (and coadds.npz, raw_manifest.csv – hashes listed in INPUTS.sha256); these live in a sibling `../desi` folder that is not part of this folder. Nothing regenerated. Shipped tables spot-checked: simulation.csv correct-position counts 2424 / 2383 (compact star/north) and, from README, 2255 / 2188 (exponential) = 59.2%/58.2%/55.1%/53.4% of 4096 (README "53–59%"); tenfold signal 4057/4096, 3617 above Δχ²≥9; power.csv Hβ 0.875±0.386, [Ne III] 1.012±0.615, predicted S/N 0.877, 279/16,384 injections >3σ vs 24 nulls and 16,384/16,384 at ×10; measure.csv has the per-visit line fluxes. All agree with REPORT.md.

**Referee notes.** The conclusions are negative/limiting and worded appropriately (no artificial-signal claim, "no localization value", rank statistics "have no global significance interpretation", lines were inspected before the hypothesis was formed, both visits share instrument and sightline, no independent epoch). FAIL is for reproducibility: the DESI spectra extracts are outside this folder. Also: the 4.63σ combined secondary-line statistic (2/580 shifts) is post hoc and shares templates/lines that informed the hypothesis; MAST "zero coverage" is a snapshot query (cannot be rechecked offline); a draft shuffle bug (tied [O III] to the first [O II] member) was found and fixed – the fix is documented.

## What was excluded from staging and why

Nothing: every file in Codex's bundle was staged.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can two DESI visits separate the 8378 A emission source from a neighbor given the fiber geometry?
- Headline: No: at observed brightness simulations pick the right position only 53-59% of time; ordinary z~0.6728 ELG remains plausible; nothing establishes an artificial signal
- Numbers rerun: Reran replay.sh in scratch copy with ../desi and ../imaging side by side (INPUTS.sha256 OK; lines.py/source.py/power.py regenerated; SHA256SUMS of all outputs OK); spot checked measure.csv, decoys.csv (0.19, 256/580), simulation.csv (2424/2383 of 4096), sources.csv chi2 11.77/12.66/11.04 against REPORT
- Referee notes: HST/JWST MAST non-coverage claim not checkable offline (only archived query logs/VOTables); requires sibling desi/ and imaging/ folders (not inside study folder); 4 inputs from siblings hashed OK; post-look power analysis and previously inspected lines used for hypothesis so ranks have no global significance (stated); wording conservative

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
