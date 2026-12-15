# Referee record: radio_follow2

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Is the Parkes HIP 113368 line (P20-09) recurrent on 24 June and 16 July 2017?
- Headline: The same kind of drifting line appears on both dates, with a companion line 9,843 Hz lower. Interference is consistent. The published scorecard is unchanged.
- Numbers rerun: Pair and track controls and the header/metadata part of `replay.py` ran (pairs 2048/0/0, 1024/0/0/1024, planted min 0.992). `replay.py` then aborts: `slices.npz` is absent.
- Notes: The tabulated correlations (0.438, 0.574, …) cannot be recomputed. In `results.json` I found 0.438, 0.794, 0.824, 0.999918, 0.029 and 3523. I could not find 0.573, 1.588, 2.747, −0.0170 or −0.0481 as literals; they may be rounded or nested. The header declination conflict (4,482″) and the −73,794 Hz Doppler offset are in `results.json`. The README says the July offset is exploratory and no false-alarm probability applies. The 17-channel companion search is post hoc.

## Excluded from staging

- `slices.npz` (5,853,008 bytes, SHA256 `3fbf5b4c9025502a5cde4e414d818d4c04f16e5c38a73f218b280adba7bf7365`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does the Parkes HIP113368 (P20-09) published Fig 9a panel match a specific archive date, and does a repeat/companion line appear on other dates?
- Headline: Panel matches 16 Jul 2017 (6th obs); a similar drifting line also on 24 Jun, 22 days earlier; a companion line 9,843 Hz lower on both dates; consistent with interference
- Numbers rerun: Reran verify.sh (SHA256 check + replay.py, 8 s) in scratch copy: passed, results.json unchanged and checksums intact; raw archive refetch not possible (no network), only the extracted slices.npz/panels.npz were used
- Referee notes: Original first-panel date test FAILED and is disclosed; date identification rests on a held-out background-pixel match (July >=0.9999 vs June <=0.029); companion offset (-3523 ch) is exploratory from July and r=0.438/0.573 cell correlation is modest; fitted slopes differ 3x between dates (-0.017 vs -0.048 Hz/s) so "same kind" is loose; header Dec conflicts with published coord by 4482 arcsec; no false-alarm probability; wording does not claim ET and says interference-consistent

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `raw/p19_4.npz` | 111159 | 49f0648f517430746a5ae6a74673ab5d11c81bd288a8ca040763f618c4197536 | work folder |
| `raw/p2_4.npz` | 111153 | ce5a962d5224a0e9fea95303b885dbd76978cc76fa59c7666aeb2fac4576218f | work folder |
| `raw/p31_16.npz` | 443591 | 2c63858246703358c4eee4ca65c35a095944695b66d743fb564c9d27aa936d0d | work folder |
| `raw/p31_4.npz` | 111446 | 0343114a531137f60eb2e1f91f5058c5efda491ac6d0421eb54f164450cb03d6 | work folder |
| `raw/p32_16.npz` | 443708 | 9c3cc661718ca5ea1f67b33a43dde02c24229e704c2b56cdc19c051b27abf129 | work folder |
| `raw/p33_16.npz` | 443631 | 5fe121e1e0f18d443741b7a9f2fc54da77833231d5a6c5fffbf668ad53ce01aa | work folder |
| `raw/p34_16.npz` | 443672 | 2563b946d367eaa15d67eb229dd22082057e2873fc6bbcd0411e586724bb8a1d | work folder |
| `raw/p35_16.npz` | 443323 | 4d32a844efa581577e440c0ca90e9e44313c78340a17f38a60a1b2e52ce907a9 | work folder |
| `raw/p36_16.npz` | 443286 | 0a69920f9f5102e3d98a20d0fc4de9afbccc1465f1cd5771d6631e351234d2b2 | work folder |
| `raw/p42_4.npz` | 112359 | 12ca068b62157d811be9fd20cc04338e282e54e2f70211b63220a22fc5db13aa | work folder |
| `raw/p48_16.npz` | 444990 | 36291f73f681602ba1f43836a383c5c983bddaef2db69c30cf6c5663663357f4 | work folder |
| `raw/p48_4.npz` | 111822 | ea6eed1f2b0d3f621b8220caf5b73d178356ca449662902c813ea48fdae11b3e | work folder |
| `raw/p49_16.npz` | 445151 | c5ae2295f0af0582adc2396de7a6c5d75a882721ce110d3d216df74b00820c80 | work folder |
| `raw/p50_16.npz` | 444944 | 1fd4d1b699fce5e31d92e63bf47c166d9fc5727ea78fd45e4786cfd4f24e9ccf | work folder |
| `raw/p51_16.npz` | 445087 | cf732e9bc9b00abbcb5142b124100e9fb51be8b40f132149d71f362c402650f3 | work folder |
| `raw/p52_16.npz` | 445273 | d939b00bb114784c5daa0ed7499ed6fe1b066b7c6d3b94a28ea1347041ce7737 | work folder |
| `raw/p53_16.npz` | 445236 | fd116cd69a25ec1282ea452ea0ad5e4204e5c9def64cb2a1c561438659e38fbb | work folder |
| `slices.npz` | 5853008 | 3fbf5b4c9025502a5cde4e414d818d4c04f16e5c38a73f218b280adba7bf7365 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Still excluded: The `cache/` (about 677 MB) and `pkg/` stay out; `slices.npz` and `raw/` slices are included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
