# Referee record: radiosource

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Does a companion line track MLc8, and is anything else common to all 32 scans?
- Headline: The spacing between the two lines rose from 247,852 to 248,783 Hz. Neither the HIP 62207 spacing nor a fixed ratio predicts the 14 extra scans. Nothing else repeats.
- Numbers rerun: `census.py` reran and its output equals `census.txt` (1,006,589 offsets tested, 0 hits). `nearby.py` and `stress.py` abort (`../mlc8`, `tails.npz` absent).
- Notes: `stress.txt` matches the README (max 6.48163; 2,046 cells; max recurrence 2; 3,537 of 4,096 permuted as recurrent). `nearby.txt` has the scan 57 spacing 248,783.26. The headline numbers rest on the missing raw chunks.

## Excluded from staging

- `.gitignore` (32 bytes, SHA256 `ee10f77d6fcea9e53aca40d292b7a5a377c51622f0ff28e782275c447cf3e0db`): housekeeping file.
- `extra.npz` (7,626,367 bytes, SHA256 `b07e73bba854ba35929290864e1936582cd7f51d49c9685b930d0bb883571a83`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).
- `tails.npz` (14,380 bytes, SHA256 `2949ea20497285685c9d8bf4353b775f27abd8c7191a563829162958a9830534`): second binary array: only one .npz/.npy per study is staged.

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz; removed line for excluded tails.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does the nearby companion line (about 248 kHz from MLc8) track MLc8 over 3 h, and does any other line share MLc8's drift elsewhere in the full FFT band?
- Headline: Spacing rose 247,852 to 248,783 Hz; the 3-scan spacing/fixed ratio missed all 14 extra scans by more than 2 channels (scores -1.97/-2.02); no other translated feature cleared planned score 8 (max 6.48)
- Numbers rerun: Reran census.py, stress.py, nearby.py on portable npz summaries (about 3 s); outputs identical to .txt files; SHA256SUMS OK; raw-range extraction/independent decoder not rerun (needs cache/network files not present)
- Referee notes: Raw-cell checks (1,120 hashed ranges) not verifiable here, only portable summaries; scores are robust-scale, not Gaussian (README says empirical scale about 1.26; at threshold 5 permuted controls recur as often); null result with limited power, README disclaims common-origin or hardware claims

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `extra.npz` | 7626367 | b07e73bba854ba35929290864e1936582cd7f51d49c9685b930d0bb883571a83 | bundle |
| `tails.npz` | 14380 | 2949ea20497285685c9d8bf4353b775f27abd8c7191a563829162958a9830534 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 2 lines); each was checked against the file.

Still excluded: The archive chunks behind `extract.py` (work `src/`, about 160 MB) stay out; `extra.npz` and `tails.npz` are included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
