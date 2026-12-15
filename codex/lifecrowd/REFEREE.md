# Referee report: lifecrowd

**Verdict: PASS-WITH-NOTES**

**Question.** Is Tabby's Star's agreement with the expected eight brightness-change signs (Texas/Tenerife g′/r′, two apertures, 2019 Sep 3 TESS dip/rise) unique among field stars, and is it robust to calibration choices?

**Headline.** No: 9 of 341 other stars (6/306 complete-case) match all eight signs with the old procedure, one near-twin in G/BP−RP; none has a closer joint RMS; changing reference stars or median order breaks the target's own match; TESS dip itself robust; no planet/recurrence/technology claim

**Numbers rerun.** `phases.py` reruns and matches phases.txt. All other scripts (rerank, neighbors, pairs, legacy, anchoring, originalanchors, control, astrometry, check.py) abort: ground.npz / tpf.npz (ground and TESS pixel photometry) are not shipped. Independent recount from shipped rerank.csv (342 rows; target = Gaia 2081900940499099136, rms 0.2146 pp, hit=1): excluding the target, 341 stars, 9 hits (6 of 306 complete); 0 with smaller RMS; table subsets within 1 G/0.5 BP−RP: 11, 2 hits (1/10 complete); within 2 G/0.85: 44, 6 (4/40) — all identical to README's table and rerank.txt.

**Referee notes.** The headline (uniqueness fails) is supported by the recount of the shipped per-star table, but the table's upstream photometry (48-row reproduction to 1e-9, new vs old calibration table, 4/36 vs 4/32 time-control pairs, astrometry) was not regenerated. Wording is well hedged ("no new claim… private retrospective stress test", frequencies are descriptive, not probabilities). Caveats: the sign test is one correlated test (two apertures share photons); the comparison pool relaxes the original quality cuts and favours bright stars; the 'new' calibration was adopted after the old one disagreed (post-look FACTOR/PLAN_ADD locks are local, not external); a 9″ isolation rule would exclude both the target and its twin, so the control counts depend on that choice (7/228 if the target is kept by exception).

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `ccd.npz` | 535096 | `677cb4e7ee405b96a5509407ee87a36467a10e8886e2cc86350899a9ebd0eedb` | array file; only one .npz/.npy per study is staged |
| `ground.npz` | 3311159 | `f107ded51e67d655cdf611a0fd5abbaae7e50570421a7c5335bdb9e87ee8e3b4` | array file; only one .npz/.npy per study is staged |
| `images.npz` | 4714 | `f73e5f34903decdcae39d9fe4539b04d104b0eb114c9d5bb74a4dd450338e038` | array file; only one .npz/.npy per study is staged |
| `positions.npz` | 626198 | `f506023aa43d01a10f70482660d4d3852b71b58ab7c1481468ec6e3a2fa01c7b` | array file; only one .npz/.npy per study is staged |
| `tpf.npz` | 1348204 | `6617f635462f41c9a4272a5b8cf4463e55639ca5769390094baf13034c13e9d3` | array file; only one .npz/.npy per study is staged |

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `ccd.npz` | 535096 | 677cb4e7ee405b96a5509407ee87a36467a10e8886e2cc86350899a9ebd0eedb | bundle |
| `ground.npz` | 3311159 | f107ded51e67d655cdf611a0fd5abbaae7e50570421a7c5335bdb9e87ee8e3b4 | bundle |
| `images.npz` | 4714 | f73e5f34903decdcae39d9fe4539b04d104b0eb114c9d5bb74a4dd450338e038 | bundle |
| `positions.npz` | 626198 | f506023aa43d01a10f70482660d4d3852b71b58ab7c1481468ec6e3a2fa01c7b | bundle |
| `tpf.npz` | 1348204 | 6617f635462f41c9a4272a5b8cf4463e55639ca5769390094baf13034c13e9d3 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 5 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
