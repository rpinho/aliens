# Referee record: mlc8_check

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL** (blind referee, batch 02)

* Question: Are the 18 archived MLc8 Green Bank spectra decoded correctly (two independent decoders, byte-range hashes)?
* Headline: All 4,718,592 values (288 integrations x 16,384) match between HDF5 and independent bit-plane decoders; 96 rows match the published cutout; ten scans have a 1 s catalogue timestamp lag
* Numbers rerun: audit.py/raw.py need the original mlc8 cache + sparse HDF5 byte ranges (630 ranges, 904 MB) and h5py/hdf5plugin/liblz4 - none present; no rerun possible. Read-only consistency checks of RECEIPT.txt/RAW.txt: 18 scans all "complete", 18 x 16 x 16384 = 4,718,592, 10 of 18 scans with lag 1, 96 matching published-cutout rows (6 scans x 16), all "True (16,16384)"
* Referee notes: This is a receipt, not independent evidence: the claims are plausible and internally consistent, but a referee cannot reproduce them here. `run.sh` also needs `uv` + network-free wheel cache. SHA file refers to ../../mlc8/deliver/ which is not in this batch. README itself says the original 15 GB files are not digest-covered. No overclaiming of astrophysics; purely data-integrity statement.
* FATAL item: mlc8_check** - the raw decode audit cannot be repeated without the original mlc8 cache and sparse HDF5 byte ranges; only the receipts can be read.

## Staging

Nothing was excluded.

Checksum lists edited: the lines for the excluded files above were removed from `SHA`; all other lines are unchanged.

`SHA` lists two files in Codex's working folder outside this bundle (`../../mlc8/deliver/times.json`, `../../mlc8/deliver/snippet.npz`); it is left unchanged.

Amendment 1 not applied: the audit needs the original 15 GB archive files (630 byte ranges, about 904 MB) that were never part of Codex's bundle; the cause is not a staging omission.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Are the 18 extracted Green Bank spectra for MLc8 correct (HDF5 vs independent bit-plane decode; alignment with published cutout)?
- Headline: All 4,718,592 values match between two decoders; 96 shared rows match published cutout exactly, no neighbor/reversed alignment matches
- Numbers rerun: not rerun: audit.py/raw.py need the original sparse-file cache (630 byte ranges, 904 MB) and uv/liblz4 not present here; independently verified from mlc8/snippet.npz vs mlc8/window.npz that all 96 rows match exactly at channel offset 5463 (scans 33-38)
- Referee notes: decoder-agreement and header claims (timestamp 1 s lag, RA/Dec) only checkable from stored RECEIPT.txt/RAW.txt receipts; does not hash whole files (disclosed); integrity only, no science claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Still excluded: The sparse HDF5 byte ranges (630 ranges, about 904 MB) stay out, so `audit.py`/`raw.py` cannot rerun; the receipts are included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
