# Referee report: ir_wide

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

**Question.** What is the smallest per-band tolerance for which a 4000–5000 K star plus one extra blackbody (100–2200 K) reproduces Hestia-2's four WISE bands?

**Headline.** Needs ≥0.143 mag on W2–W4 (AllWISE, W1-normalised); none at 0.10, 1,712 combinations at 0.20; 0.174–0.181 for cryogenic All-Sky / frame subsets; 0.107–0.173 under W3/W4 zero-point perturbations; "answer changes with the error allowance", not a component count

**Numbers rerun.** `replay.sh` stops at `models.py`/`same.py`: vega.fits (CALSPEC alpha_lyr_stis_011, hash asserted in code) is not in the folder, so no synthetic photometry can be computed. `SHA256SUMS` check passes for listed files. Hand-checked shipped sensitivity.csv: baseline min_max_mag 0.1427 (n02 = 1,712 at the 0.20 limit), offset rows range 0.1071–0.1732; pairs.csv/prior.json hold the AllWISE magnitudes (W1 10.611, W2 10.208, W3 8.657, W4 7.125); README numbers agree with these files. The 0.174/0.180/0.172/0.181/0.179 rows could not be located in any shipped table and were not verified.

**Referee notes.** Wording is appropriately restrained: stresses W4 calibration sensitivity (formal W4 error 0.102 mag ≈ the 0.10 cut, so a 0.10-mag claim would be fragile), says the three-component example just interpolates three colours, no temperature measurement, All-Sky and AllWISE reuse the same exposures, no technology inference. FAIL is due to the missing Vega spectrum (public and hash-pinned; adding it would allow a rerun). The control claims (4,096/4,096 positives, 0/4,096 excluded, 53/4,096 scrambled) cannot be checked without it.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `vega.fits` | 288000 | `60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa` | raw/archive data (.fits) |

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can one star plus one extra blackbody fit the four WISE bands of J025411.56+055258.2, and how does that depend on tolerance?
- Headline: Needs >=0.143 mag per band (AllWISE; 0.174-0.181 for cryogenic All-Sky variants); none at 0.10, 1712 combos at 0.20; cannot establish number of components
- Numbers rerun: Reran replay.sh in scratch copy (models.py and same.py; SHA256SUMS OK): 0.1427 AllWISE, 0.1739 All-Sky, 0.1805 median-of-19, 0.1722 drop-one, 0.1811 first group, 0.1789 second group, 0.111 free-normalization, perturbation range 0.107-0.173, 4096/0/53 control counts, all match README
- Referee notes: Network fetch (fetch.py) not rerun; frame data are bundled CSVs; 0.20-mag count 1712 and 0.007 mag 3-component example not independently located in output but consistent with printed intervals; wording explicitly hedged (tolerance-dependent, no technology inference); W4 error fragility noted by authors

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `vega.fits` | 288000 | 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

`vega.fits` (CALSPEC alpha_lyr_stis_011, 288000 bytes, sha256 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa) is left out of this repository and the Zenodo archive from 2026-12-15: its FITS header carries its author's local file path. The same file, with that hash, downloads from https://archive.stsci.edu/hlsps/reference-atlases/cdbs/calspec/alpha_lyr_stis_011.fits.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
