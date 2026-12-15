# Referee report: lifeanchor

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

**Question.** Can Tabby's Star (KIC 8462852) hide a repeat of its 2011 Kepler event at a period of 1035.10–1035.12 d (published window 2, Madurga-Favieres et al. 2026), given the Kepler, TESS, 2016 Maui and 2025 LCO data?

**Headline.** A simple repeating transit over an otherwise steadily fading star fails. The 2011 Kepler event would have to hide a brief 0.67% rise in the underlying light, which is plausible during the star's own deep dips. The 2016 and 2025 ground data cannot exclude the period. "Keep this period unresolved." The README states there is no evidence of life or technology.

**Numbers rerun.** `SHA256SUMS` check: all listed files OK. Reran `times.py` and `reconcile.py` (2 s): `times.txt` and `reconcile.csv` match the shipped files byte for byte. `strictly.py`, `physical.py`, `counter.py`, `pre.py` and `tests.py` stop with `FileNotFoundError` for `tess15.fits` or `q8.fits`. `trials.py` and the Maui and LCO scripts stop on the missing `phot.npz`. Shipped output tables agree with the README: 0.359% observed vs 1.022% predicted; minimum required rise 0.489%; maximum depth scale 0.418; 0.7% allowed brightening admits all 69 shifts; physical grid minimum 0.335% over 252 shapes, ≥0.355% for the 113-shape subset; deep-dip injection test 71% recovery and 44% false hits against 99.7% and 0.24% mission-wide.

**Referee notes.** (1) The decisive Kepler and TESS calculations cannot be rerun here. `q8.fits`, `tess15.fits` and `phot.npz` are absent. The 2016 and 2025 ground results also need the private 3.9 GB of raw science frames and `phot.npz`. `METHODS_REPLAY.md` says "all these files are already present", which is wrong for these files. (2) Because those files are missing, I only read the shipped CSVs and did not recompute them. They are consistent with the README. I did not check the 102/48,684 and 19/69 pair counts. (3) The README quotes 0.67% for the required rise, while `strict_bins.csv` gives 0.663%, so it should read 0.66%. This is a rounding slip. (4) The wording is careful. It treats the period as unresolved, says the calibration does not support exclusion, and attaches no technological claim. With the missing inputs restored I would expect PASS-WITH-NOTES. (5) The README's own caveats stand: the corrected-flux model assumes a single transit shape, stress-test rates are not probabilities, the 2016 and 2025 calibration is weak (the 2025 ring photometry has a template scale that flips from 3.02 to −0.45 without Maui), and the study is exploratory and post-hoc.

## Amendment 1 restage

The first blind pass gave **FAIL (cannot be rerun here)**: SHA256SUMS passes for listed files, but the photometry inputs are not in the folder: kepler.npz, phot.npz, q8.fits, tess15.fits are absent, so `strictly.py`, `physical.py`, `local.py`, `tests.py` all abort (FileNotFoundError). Only `times.py` (ephemeris/visit timing table) ran. Shipped outputs spot-checked against README: strict.csv min required rise 0.489% and max depth scale 0.418 (README 0.49%/0.42); strict.txt 43 quality-zero samples, 42 successive decreases in both PDC and SAP; physical grid 252 combos min rise 0.335%, 113-shape TESS-RMS subset 0.355%; ceiling.csv: 0.7% permitted rise lets all 69 shifts admit a unit-scale dip, 0% allows none; flank_summary/ceiling numbers consistent.

That failure was caused only by staging leaving out a file the claim rests on, so `kepler.npz` was restaged from Codex's bundle (one result file, under 5 MB; study under the 10 MB cap) and the study was refereed blind again, once. The verdict above is from that second pass.

It stays a FAIL: the remaining missing inputs are FITS reference/archive files (and, for lifeanchor, an npz over 5 MB), which the staging rules exclude and Amendment 1 does not cover.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `ccd16.npz` | 2634979 | `c359d31a50281868bd18c69423b09602b0b0f6ed3ec02928b509f1a028c35342` | array file; only one .npz/.npy per study is staged |
| `fixed_bc.npz` | 756064 | `c44052162a5b0df6efdeb0c3da6f6ef6cebbfdb4c3329a4e95eed0c15fdd05d2` | array file; only one .npz/.npy per study is staged |
| `fixed_median.npz` | 718213 | `4beea6a48d8d5885a3c992ea28cb42f4fa2420a03f903b4a023effc62c17857b` | array file; only one .npz/.npy per study is staged |
| `kron_bc.npz` | 758405 | `5f8faba7f8df2bd9d0de7fe318e0cbb59cea2f262e72f87f72b1b4e43b878ce7` | array file; only one .npz/.npy per study is staged |
| `kron_median.npz` | 719971 | `8b2d88ab6437981f40fd1fae3414e5911bcbe26600b8dbe303eb0574a0eb1bf2` | array file; only one .npz/.npy per study is staged |
| `measure.npz` | 2343939 | `6485c17fafa929bf5d2a0fbb0e9846a212eac01ebd97d366858ad3fa2ccdb57e` | array file; only one .npz/.npy per study is staged |
| `phot.npz` | 6631340 | `2b22212be9ca0dd47ef5c7006b1b0bf277f4d680d20509dc8e5ad624a1d76462` | array file; only one .npz/.npy per study is staged |
| `q8.fits` | 357120 | `7db92be90bcae41ccfd9f91d86eed24e36a32174c9b13dd36a1bf68aa82eb548` | raw/archive data (.fits) |
| `tess15.fits` | 1906560 | `f80cc148ebaffccf30e0b9e23121eb363357b95248b2f8154695864c88eb4479` | raw/archive data (.fits) |
| `tests.csv` | 930371 | `9c7804df818244f70b4bbfaacb621044da7635e58c93f512624dd4a82e114058` | over 500 KB |

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can Tabby's Star hide a repeat at 1035.10-1035.12 d (nominal BJD 2455624.834 Kepler Q8) behind the 2011 event, given Kepler Q8 and Maui 2016/LCO 2025 ground photometry?
- Headline: A simple repeating transit over steadily fading source fails (needs 0.67% underlying brightening in 4.58 h; occultation grid min rise 0.335%) but such rises occur during deep dips, 2016/2025 checks cannot exclude it; period stays unresolved
- Numbers rerun: Reran compact replay.sh in scratch copy (15 s) end to end; all SHA256SUMS entries OK (generated strict.txt/phys.txt/tests.csv/npz byte-identical); spot-checked strict.txt (43 samples/42 decreases), phys.txt (252 combos min rise 0.00335; 113 shapes 0.355%), ceiling.csv (0.42 scale at zero rise; all shifts allowed at 0.7%)
- Referee notes: Raw LCO science data (3.9 GB) not present so full re-extraction (pack.py/rings.py/download scripts) not rerun; ground-based 2016/2025 photometry numbers rest on archived npz/csv intermediates; exploratory, post-look, not externally preregistered; 1.1% reference depth is not a fitted bandpass depth; conclusion appropriately inconclusive/hedged with explicit no-evidence-of-life statement

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `ccd16.npz` | 2634979 | c359d31a50281868bd18c69423b09602b0b0f6ed3ec02928b509f1a028c35342 | bundle |
| `fixed_bc.npz` | 756064 | c44052162a5b0df6efdeb0c3da6f6ef6cebbfdb4c3329a4e95eed0c15fdd05d2 | bundle |
| `fixed_median.npz` | 718213 | 4beea6a48d8d5885a3c992ea28cb42f4fa2420a03f903b4a023effc62c17857b | bundle |
| `kron_bc.npz` | 758405 | 5f8faba7f8df2bd9d0de7fe318e0cbb59cea2f262e72f87f72b1b4e43b878ce7 | bundle |
| `kron_median.npz` | 719971 | 8b2d88ab6437981f40fd1fae3414e5911bcbe26600b8dbe303eb0574a0eb1bf2 | bundle |
| `measure.npz` | 2343939 | 6485c17fafa929bf5d2a0fbb0e9846a212eac01ebd97d366858ad3fa2ccdb57e | bundle |
| `phot.npz` | 6631340 | 2b22212be9ca0dd47ef5c7006b1b0bf277f4d680d20509dc8e5ad624a1d76462 | bundle |
| `q8.fits` | 357120 | 7db92be90bcae41ccfd9f91d86eed24e36a32174c9b13dd36a1bf68aa82eb548 | bundle |
| `tess15.fits` | 1906560 | f80cc148ebaffccf30e0b9e23121eb363357b95248b2f8154695864c88eb4479 | bundle |
| `tests.csv` | 930371 | 9c7804df818244f70b4bbfaacb621044da7635e58c93f512624dd4a82e114058 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 10 lines); each was checked against the file.

Still excluded: Raw LCO/Maui science frames (`../data`, about 3.9 GB) stay out; the derived photometry arrays are included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
