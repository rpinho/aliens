# Referee record: lifemir

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Can WISE localize Hephaistos F's 12 µm excess: on the star, or at the published centroid 0.70″ away?
* Headline: No. At catalog S/N the two WISE tests detect a 0.70″ offset in only 14% (Gaussian) and 16% (empirical) of simulations at a 1% false-alarm rate. The data split in time gives opposite directions. "No evidence here for technology."
* Numbers rerun: Ran in a scratch copy, no network. SHA256SUMS all OK. coverage.py reproduces coverage.txt (20 and 15 exposures). extra.py reproduces checks.txt exactly (target 2.222 and 2.022, 1 and 3 of 38 similar controls). astrometry.py regenerates relative.csv and fits.csv byte-identically. injections.py regenerates injections.csv byte-identically (S/N 5.7 Gaussian power 0.1409).
* Referee notes: The conclusion is a null or "cannot localize" result, and the wording is appropriately limited. Caveats: (1) The raw-frame rebuild (pack.py, blanks.py, qcheck.py) was not rerun. It needs the downloaded frames, which are absent, so the stamps.npz and blank.npz inputs are taken as given. (2) The "reverses in time" claim rests on 13 pairs split 7/6, and the late fits hit the ±4″ boundary. (3) W3 scores of 4.3–4.9 are explicitly uncorrected for trials and not presented as significant. (4) The 14–16% power figure assumes a known source position, and the S/N 5.7 normalization is an approximation. (5) Controls are partly overlapping, and 561 offsets are not independent. (6) The relative-1 checks (three-band cryo epoch) are inconsistent, for example Gaussian target 1.07 against 29 of 35 controls as large. The README treats that epoch as uninformative. (7) The reductions share the WISE data with the published result, so they are not independent confirmation. (8) The 2027 forecast is conditional on a single stationary source, and the "decisive" language is hedged.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `quality.npz` (910 bytes): second binary array (one .npz/.npy per study). SHA256 bd09dce64f61e4fc52a42e69af453f3d98e813b69f346d727dceff07675e0938

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

Amendment 1 (2026-12-15): the first referee pass gave FAIL because `blank.npz` (3,572,521 bytes, SHA256 633e577c4111534dbb427e130157a35cd5684da21155ad210f4c1ad471c8821c), which backs the injection-power headline, had been left out under the one-array rule. It was restaged, its SHA256SUMS line restored, and the study refereed again once; the verdict above is from that rerun. First-pass verdict: FAIL (headline detection power not regenerable without blank.npz).

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `quality.npz` | 910 | bd09dce64f61e4fc52a42e69af453f3d98e813b69f346d727dceff07675e0938 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
