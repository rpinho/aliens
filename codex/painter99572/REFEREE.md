# Referee record: painter99572

**Final verdict (Amendment 3): PASS** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

## Referee notes (blind run)

- Question: Do the three HIP 99572 peaks near 1498.44515 MHz follow one straight drift?
- Headline: No: the first peak climbs and the next two fall. The largest miss from a single line is 19.95 Hz against a 5.67 Hz limit. The peak identity is unresolved.
- Numbers rerun: `clocks.py` (4096/0/0 clock-match controls) and `tests.py` ran. `fixed.py` and `pixels.py` control sections ran. `edge.py`, the main `fixed.py` and `pixels.py` runs, and `replay.py` abort.
- Notes: `window.npz` is absent although the README says "All six 16×49,152 windows are included". The peak offsets, scores and 20-control counts cannot be recomputed. The stored `peaks.csv`, `decision.json` and `fixed.json` agree with the README (25.67/43.01/20.97; 19.945 Hz; 4,713 higher). The Fig. 10 clock reading (decimal digits are seconds of day) is documented in `clocks.csv`. Wording is cautious.

## Staging note

The README says all six windows are included. They are in Codex's bundle as `window.npz` (15.9 MB), which is over the staging limit, so the published copy does not carry them.

## Excluded from staging

- `window.npz` (15,911,065 bytes, SHA256 `f4e27bbdacd720b1d57df66af6435bd2630bd0241426c97522cd16df91409e26`): binary array over the 5 MB limit (cutouts of public Breakthrough Listen archive data).

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Do the three HIP99572 visits show one straight-line drifting peak near 1498.44515 MHz as in Painter et al. Fig 10 (-0.071 Hz/s)?
- Headline: No: each visit's peak beats 20 control windows but slopes +0.04/-0.07/-0.09 Hz/s; single-line max residual 19.95 Hz > 5.67 Hz limit; fixed-drift test fails (0.60/32.32/-0.10); no claim on source
- Numbers rerun: Ran full verify.sh in scratch copy (~25 s): decision.json, fixed.json, edge.json, peaks.csv, clocks.csv, figure.json, match.json, sky.csv byte-identical; SHA256SUMS all OK; tests/replay/check passed
- Referee notes: Negative/inconclusive result worded cautiously (different emitters, changing frequency or interference left open); downloads/PDF needed to rebuild from raw not present but included windows suffice for checks; table shows 1-bin controls (3-bin control max ~11.3); clock-label interpretation (seconds since midnight) is an inference, supported by header matches and image correlations; image-match width hit plan's lower limit (disclosed, edge check fine)

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `window.npz` | 15911065 | f4e27bbdacd720b1d57df66af6435bd2630bd0241426c97522cd16df91409e26 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 1 lines); each was checked against the file.

Still excluded: The `cache/` (about 340 MB) and the paper PDF stay out; `window.npz` is included.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
