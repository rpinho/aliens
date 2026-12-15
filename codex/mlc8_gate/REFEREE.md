# Referee record: mlc8_gate

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL** (blind referee, batch 02)

* Question: Is the earlier narrowband drifting-line candidate toward HIP62207 reproduced in wider independent scans, and is it a common origin with the earlier power?
* Headline: 12 of 18 scans are present. The wider training gate passes for three ON pointings (peaks 20.9, 39.1, 41.9 against a strongest competitor of about 5). The fixed track scores 5.99996 across three OFF pointings against zero of 3,010 controls, and 68.78 across six earlier scans. "No independent astronomical detection follows", and interference is a plausible concern.
* Numbers rerun: `sh check.sh` ran in 2.7 s. The checksum step passed, but early.py then crashed with FileNotFoundError on `../cache/72331.npy`. Run directly, recheck.py also fails, because wide() returns None without the cache (TypeError). No number could be compared against WIDE.txt. Only the shipped snippet.npz (6×16×4096) is present.
* Referee notes: README states "The cache contains reduced spectra, headers and original range hashes for scans 27–38" and claims byte-identical replay from a clean clone, but no cache/ directory exists in the bundle or at the parent level. The result therefore cannot be checked from what is here. WIDE.txt is only checksum-verified, not reproduced. Wording is otherwise cautious: no detection claim, the early and late origins are flagged as unresolved, and the overlapping-shift caveat is given. If cache/ is supplied it could probably become PASS-WITH-NOTES. Further caveat: the 5.99996 OFF-track score is a scaled statistic with overlapping shifts, and it shares data with the published cutout.
* FATAL item: mlc8_gate: the `cache/` directory (reduced spectra, headers, range hashes for scans 27–38) that the README says is bundled is missing. `check.sh`, `src/early.py` and `src/recheck.py` all fail at the first cache read. None of the WIDE.txt numbers (peaks, tracks, scores) can be reproduced here.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `cache/72331.json` (4,243 bytes): cache/vendored folder. SHA256 8dfa4d5ce67d612155e64f557db27cb4cfe6d90c8da2c8b320f96a75cd39c40c
* `cache/72331.npy` (1,048,704 bytes): cache/vendored folder. SHA256 c6e9bb57c919289d6ba7378cf93572ccd9102ecbed9ca940ee1440915cf47e16
* `cache/72333.json` (4,242 bytes): cache/vendored folder. SHA256 42dd1c8792f4725c6eeef8460421a28ed0867f0a30791a3406e70d793be72742
* `cache/72333.npy` (1,048,704 bytes): cache/vendored folder. SHA256 5a4fe3cbf39c812077e6696f7812e8e28e77543402d432f416bc9213c1670a90
* `cache/72335.json` (4,243 bytes): cache/vendored folder. SHA256 2d66e613a6d9ae24065f9bbb6920f96fd6b3666bcfe1887ab02bd8a5d1982270
* `cache/72335.npy` (1,048,704 bytes): cache/vendored folder. SHA256 2501704c12f36a0ed9b3ae843aaeb5c1c3b7f2b87a8e1c6c14cf9fb5cb685174
* `cache/72337.json` (4,238 bytes): cache/vendored folder. SHA256 41e82f88f3f872c39ea771f05567679dcd987b377d6031064fa6ccca071e16ee
* `cache/72337.npy` (1,048,704 bytes): cache/vendored folder. SHA256 c604b1eb3b2dcb82d39dbfbd84f0441f4a204fdcc083fd80d4f8e688147b46b0
* `cache/72339.json` (4,244 bytes): cache/vendored folder. SHA256 3ee3100b6f5656855c1a823366ecae787bbc94238e69ab084c94d4407e6d1b7e
* `cache/72339.npy` (1,048,704 bytes): cache/vendored folder. SHA256 4a3f5aa4f93bec182d4584ab219ef7aac45558266e39b2270e09c82a437409e1
* `cache/72341.json` (4,243 bytes): cache/vendored folder. SHA256 e118793ee1328baf456d3dd0f4bee0fac605ec369655e2f2187d77cdb421dc3b
* `cache/72341.npy` (1,048,704 bytes): cache/vendored folder. SHA256 47b6ee3549f638a854f9bca5144a7f7c3233bccfb41c3f8b6b5d42b92b481e5d
* `cache/72343.json` (4,244 bytes): cache/vendored folder. SHA256 097640525c18d9a8daf4656d660a8b2e04ca3b508914452e71273d9fd26b729b
* `cache/72343.npy` (1,048,704 bytes): cache/vendored folder. SHA256 8a0c844f9265c8a736ee5db3418994fafd6d8c7b89b644b85d93ce9e197ac689
* `cache/72345.json` (4,242 bytes): cache/vendored folder. SHA256 6302404768a10aebb49cab51acc896980372ebe78a6a276dfec8a1d000bcc83e
* `cache/72345.npy` (1,048,704 bytes): cache/vendored folder. SHA256 187da0a00894529664ea570cc4ee47ad90d40dd94d4f9fec620bd4b2dc29291b
* `cache/72347.json` (4,245 bytes): cache/vendored folder. SHA256 13c0aa25e9efdba3db69fb0dddebe4865c57398c7c156e50aefcf58dd25b2a2f
* `cache/72347.npy` (1,048,704 bytes): cache/vendored folder. SHA256 ec94e471c759c0ec6849b98fa7a4a521a7d88c3babd93c034d624fe243e372d0
* `cache/72349.json` (4,244 bytes): cache/vendored folder. SHA256 2ba3a488ae2594d8abab79703a77b6995dfc7cf61e40d1b9bc604fc3c4c464cb
* `cache/72349.npy` (1,048,704 bytes): cache/vendored folder. SHA256 af3f35bc6c43bbabd5436651e88847ed8468245ebbb8f38123a398ced866f5cc
* `cache/72351.json` (4,244 bytes): cache/vendored folder. SHA256 d85b2148ebdc79dc02131a9e384f9e4e6adbfc499fa9c3cf69f5bad6ee5d353c
* `cache/72351.npy` (1,048,704 bytes): cache/vendored folder. SHA256 62d89385cfc53ef357dc86cd826b36a9463a60d1ce2c70d7ab020720a6298bbc
* `cache/72353.json` (4,242 bytes): cache/vendored folder. SHA256 358fb37bca7b0c155daca14ca6824a255764965762e209bea761b2a752c48b02
* `cache/72353.npy` (1,048,704 bytes): cache/vendored folder. SHA256 cf9cdb22caaeff6f4d5c196ee490186a8d25b8711e619c92b4ec0f2b49d527cb

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

`src/SHA` also listed the excluded `cache/` files; those 12 lines were removed too. Its remaining lines (deliver/times.json, deliver/interim.json) are checked from the study root by `src/verify.sh ..`.

Staging error, corrected: the first referee pass flagged `SHA256SUMS` failing on `src/SHA`. That was caused by the staging edit above, not by Codex. The `src/SHA` line in SHA256SUMS was updated to the edited file's hash (old 39efbfaa105ae7095b9ee08237992dcc2dffcd36c62e06d979d88f83780845ea, new 09ad7732c53356fd3619a16f396572f3f414af879c5e7f532cd77bf00eb53980) and the study refereed again once; the verdict above is from that rerun, which still fails because `cache/` is absent.

Amendment 1 not applied: the claim rests on the 12 reduced-spectra arrays in `cache/` (12 x 1,048,704 bytes plus headers, about 12.6 MB), more than the one-file 5 MB / 10 MB study cap allows.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Does the wider (central 1024-channel) training criterion pass for the three HIP62207 on-target scans, and does the fixed track hold across intervening OFF scans (12 of 18 scans)?
- Headline: Training gate passes: peaks 20.89/39.13/41.88 vs best competitor ~5; OFF track scores 5.99996 with 0/3010 shifts as high; early fit alone only 2.21; common origin unresolved, interference plausible
- Numbers rerun: Ran check.sh in scratch copy (~3 s): SHA256SUMS OK, WIDE.txt reproduced exactly by recheck.py, src/verify.sh numbers identical; BUT check.sh aborts at 'cmp REPORT.txt' (does not print REPLAY_OK) because src/REPORT.txt starts with 12 'cache/...: OK' lines that src/SHA no longer emits (SHA was trimmed to 2 entries)
- Referee notes: Packaging defect: shipped check.sh fails and README claim of byte-identical clean-clone replay no longer holds (numbers themselves unaffected; fix by regenerating REPORT.txt); only 12 of 18 scans present so full late check pending; shared data with published cutout so not independent detection; scores are scaled power stats on overlapping shifts; wording appropriately cautious

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `cache/72331.json` | 4243 | 8dfa4d5ce67d612155e64f557db27cb4cfe6d90c8da2c8b320f96a75cd39c40c | bundle |
| `cache/72331.npy` | 1048704 | c6e9bb57c919289d6ba7378cf93572ccd9102ecbed9ca940ee1440915cf47e16 | bundle |
| `cache/72333.json` | 4242 | 42dd1c8792f4725c6eeef8460421a28ed0867f0a30791a3406e70d793be72742 | bundle |
| `cache/72333.npy` | 1048704 | 5a4fe3cbf39c812077e6696f7812e8e28e77543402d432f416bc9213c1670a90 | bundle |
| `cache/72335.json` | 4243 | 2d66e613a6d9ae24065f9bbb6920f96fd6b3666bcfe1887ab02bd8a5d1982270 | bundle |
| `cache/72335.npy` | 1048704 | 2501704c12f36a0ed9b3ae843aaeb5c1c3b7f2b87a8e1c6c14cf9fb5cb685174 | bundle |
| `cache/72337.json` | 4238 | 41e82f88f3f872c39ea771f05567679dcd987b377d6031064fa6ccca071e16ee | bundle |
| `cache/72337.npy` | 1048704 | c604b1eb3b2dcb82d39dbfbd84f0441f4a204fdcc083fd80d4f8e688147b46b0 | bundle |
| `cache/72339.json` | 4244 | 3ee3100b6f5656855c1a823366ecae787bbc94238e69ab084c94d4407e6d1b7e | bundle |
| `cache/72339.npy` | 1048704 | 4a3f5aa4f93bec182d4584ab219ef7aac45558266e39b2270e09c82a437409e1 | bundle |
| `cache/72341.json` | 4243 | e118793ee1328baf456d3dd0f4bee0fac605ec369655e2f2187d77cdb421dc3b | bundle |
| `cache/72341.npy` | 1048704 | 47b6ee3549f638a854f9bca5144a7f7c3233bccfb41c3f8b6b5d42b92b481e5d | bundle |
| `cache/72343.json` | 4244 | 097640525c18d9a8daf4656d660a8b2e04ca3b508914452e71273d9fd26b729b | bundle |
| `cache/72343.npy` | 1048704 | 8a0c844f9265c8a736ee5db3418994fafd6d8c7b89b644b85d93ce9e197ac689 | bundle |
| `cache/72345.json` | 4242 | 6302404768a10aebb49cab51acc896980372ebe78a6a276dfec8a1d000bcc83e | bundle |
| `cache/72345.npy` | 1048704 | 187da0a00894529664ea570cc4ee47ad90d40dd94d4f9fec620bd4b2dc29291b | bundle |
| `cache/72347.json` | 4245 | 13c0aa25e9efdba3db69fb0dddebe4865c57398c7c156e50aefcf58dd25b2a2f | bundle |
| `cache/72347.npy` | 1048704 | ec94e471c759c0ec6849b98fa7a4a521a7d88c3babd93c034d624fe243e372d0 | bundle |
| `cache/72349.json` | 4244 | 2ba3a488ae2594d8abab79703a77b6995dfc7cf61e40d1b9bc604fc3c4c464cb | bundle |
| `cache/72349.npy` | 1048704 | af3f35bc6c43bbabd5436651e88847ed8468245ebbb8f38123a398ced866f5cc | bundle |
| `cache/72351.json` | 4244 | d85b2148ebdc79dc02131a9e384f9e4e6adbfc499fa9c3cf69f5bad6ee5d353c | bundle |
| `cache/72351.npy` | 1048704 | 62d89385cfc53ef357dc86cd826b36a9463a60d1ce2c70d7ab020720a6298bbc | bundle |
| `cache/72353.json` | 4242 | 358fb37bca7b0c155daca14ca6824a255764965762e209bea761b2a752c48b02 | bundle |
| `cache/72353.npy` | 1048704 | cf9cdb22caaeff6f4d5c196ee490186a8d25b8711e619c92b4ec0f2b49d527cb | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 24 lines); each was checked against the file.

`src/SHA` restored to Codex's original (its 12 `cache/` lines are back now that `cache/` is included), and the `src/SHA` line in `SHA256SUMS` set back to the original hash 39efbfaa105ae7095b9ee08237992dcc2dffcd36c62e06d979d88f83780845ea. The referee had noted that `check.sh` stopped at `cmp REPORT.txt` because of the trimmed `src/SHA` (a staging edit, not Codex's); after the restore, `sh check.sh` prints `REPLAY_OK` (checked after the referee run, not refereed again).

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
