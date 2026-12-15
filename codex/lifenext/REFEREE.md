# Referee record: lifenext

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Did LCO ground photometry (McDonald kb55, Tenerife kb81) catch the 2019-09-03 TESS dip of Tabby's Star at the predicted depth/colour?
* Headline: Direct changes have the same sign as TESS in all four g'/r' cases and are "suggestive", but the predeclared test failed (<=29% injection recovery); no planet/achromatic/technology inference
* Numbers rerun: Scratch copy: splits.py -> splits.txt identical (FP 5.64/3.73/5.56%; Kron injected 26.64% vs reversed 24.18%). Cross-read of shipped block.csv: 5/231, 59/242, 28/55, recovery 4.86% (6" linear) agree with README table. challenge.txt: 2 matches at 7 px, 1 at 10 px, 0 closer by RMS (read, not rerun)
* Referee notes: block.py, pixel.py, check.py, challenge.py need ccd.npz / controls.npz / tess15.npz which are NOT shipped, so `replay.sh` as supplied fails; the primary-test table, CCD change table and challenge ranking were not regenerated (only read from CSV/TXT). The failed predeclared test is reported honestly (held-out false triggers 4-6% vs 1% target). CCD-change table and field-comparison ranking are exploratory/post hoc and the README says so. Wording is appropriately hedged; "suggestive" is the strongest word and is supported only by sign agreement of four numbers with 1-2 comparison stars matching.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `ccd.npz` (535,096 bytes): second binary array (one .npz/.npy per study). SHA256 677cb4e7ee405b96a5509407ee87a36467a10e8886e2cc86350899a9ebd0eedb
* `controls.npz` (525,007 bytes): second binary array (one .npz/.npy per study). SHA256 c7ae569e5576dc54d1b3f1b6f292288892288b9fcd81f569a162cf7c4c5a5d79
* `tess15.npz` (35,874 bytes): second binary array (one .npz/.npy per study). SHA256 131ccf384174fc57d1e57d422c4890e1f285e3b9a2a8927f94d2f669bef27306

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `ccd.npz` | 535096 | 677cb4e7ee405b96a5509407ee87a36467a10e8886e2cc86350899a9ebd0eedb | bundle |
| `controls.npz` | 525007 | c7ae569e5576dc54d1b3f1b6f292288892288b9fcd81f569a162cf7c4c5a5d79 | bundle |
| `tess15.npz` | 35874 | 131ccf384174fc57d1e57d422c4890e1f285e3b9a2a8927f94d2f669bef27306 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 3 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
