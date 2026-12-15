# Referee record: lifehvisir

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Inventory and integrity check of the ESO VISIR B10.7 data for the target
* Headline: 56 science + 6 standard files verified; no flux or detection claim
* Numbers rerun: No script can run (all read ../raw FITS). Metadata recounted from CSVs: 56 files / 331,070,609 B, 6 / 35,733,312 B, 138 night rows, ABBA×14, 04:27:07–05:24:55, airmass 1.162–1.213, standard airmasses, throws, cycles, EXPTIMEs: all match
* Referee notes: The checksum and bit-flip claims cannot be checked here. replay.sh relies on `git diff`, so it cannot run in the staged copy

## Referee detail

- **Question:** inventory and integrity verification of the ESO VISIR B10.7 science and standard frames.
- **Rerun:** not possible, because every script reads ../raw FITS.
- **Checked from CSVs:**
  - File counts and byte totals; the ESO night query (138 rows); target list = query.
  - ABBA×14 ordering; start/end times; airmass 1.162–1.213 vs standards 1.002–1.084.
  - EXPTIME 56.9316 vs 75.9924 s; throws 8/13″; cycles 227/303.
  - Standard model fluxes and separations in models.csv.
- **Caveats:** the CHECKSUM/DATASUM, bit-flip and decompression-hash claims cannot be verified without the raw files. replay.sh relies on `git diff` and `../env`. The study makes no astrophysical claim.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
