# Referee record: spectra

**Verdict: PASS-WITH-NOTES**

## Amendment 1 restage
First blind run: **FAIL**. Reason: `replay.py` aborts because `kids_stamps.npz` is absent; only stored outputs could be compared, and they matched the README.

That FAIL came only from staging leaving out the file that backs the claim (`kids_stamps.npz`, 912,220 bytes, KiDS cutouts the replay reads). It was restaged under Amendment 1 (one file under 5 MB, study well under the 10 MB cap), the original SHA256SUMS line was restored, and the study was refereed blind a second time, once. The verdict above is from that second run.

## Referee notes (blind run)

- Question: Is the DESI 8378 Å line source (TARGETID 39627794556128565, fiber 4867) a blend with a northern neighbour (0.184" E, 1.250" N, from DECam/Legacy Surveys model)? Does any independent spectrum of the pair exist in the archives searched?
- Headline: "A second telescope sees the northern excess near 8378 Å." KiDS/OmegaCAM imaging shows a northward flux excess (r 8.47%, i 13.24% and 12.64%, 0/28 rotated controls reach it). No independent spectrum found. The study states the spectrum is unconfirmed and that a blend is supported but not established.
- Numbers rerun: `SHA256SUMS`: all files OK. `replay.py` (about 1 s, run in a temporary copy, study folder untouched) regenerated directions, checks, residual, residual_controls, registry and known CSVs. All six are byte-identical to the shipped files. Console output matches REPORT.md: r 8.47% (0/28), g 5.86% (3/28), i1 13.24% (0/28), i2 12.64% (0/28), u -7.88% (28/28). The r variant range is 7.3–9.4% with no exceedances. The residual peaks lie 0.19–0.41" from the predicted position. Archive match counts (DESI exposures 124035 and 124142 only, SDSS/LAMOST/Gaia/ESO nothing closer) come from the shipped query CSVs and reproduce. The queries and downloads themselves (refresh.py, cache.py, extract_kids.py, programs.py) were not rerun because they need the network.
- Notes: 1. The title and lead overreach a little. "2014, 2015 and 2018" implies three epochs, but the 2015 epoch is g. g is not a detection: 3/28 controls exceed it under the stated rule (3–5 across variants), and its strongest direction is 30° from the prediction (max 7.5%). The table does say 3/28, but the lead should name only r (2014), i (2014) and i (2018). 2. "Independently visible" holds only in the sense of an independent instrument from DESI/DECam. The r, i1 and i2 stacks come from one telescope and one pipeline, and they share the same controls and selection. They are not three independent confirmations. 3. The prediction-first design is plausible but cannot be verified from the package, because PLAN.md has no timestamp. The residual-subtraction check is explicitly post hoc, and the annulus maximum is a different, data-driven statistic. 4. The test compares a known blend with isolated stars, so an asymmetry is expected. The statistic shows the target is lopsided toward the predicted direction. It does not calibrate chance superposition, which the report says. The candidate centroiding also uses the blended light, with a ±0.6" guard. 5. u fails (negative contrast, unstable controls), and the report says so. 6. The imaging says nothing about 8378 Å or z=0.673. The KiDS photo-z of 0.23 is for a blended aperture. Both are correctly disclaimed. 7. The 8378 Å line itself and the "no independent spectrum" conclusion depend on archive coverage. Several DESI paths returned HTTP 404 and were not counted as non-detections, which is stated. 8. Nothing in the text presents the feature as evidence of alien life.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
