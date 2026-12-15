# Referee record: lifehaccess

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Is there archival high-resolution 3–5 µm imaging of the target?
* Headline: None verified; only VISIR 10.7 µm (56 exposures), MAST 206 rows with no JWST, empty Keck/IRAC; some archives inaccessible
* Numbers rerun: check.py fails (`../raw/*` responses not staged). Checked validation.txt against the README, and query URLs in narrow.json/last.json/sia.json against the stated boxes and cones (±0.12°, 0.1°, 0.005° = 18″)
* Referee notes: The negative result is only as good as the unstaged archive responses and the access failures (Gemini, UKIDSS, IRSA TAP). Keck and SIA control queries hit their own `TOP`/`MAXREC` caps (20, 15), so the controls show only that the queries work. It is a dated snapshot (2026-12-14)

## Referee detail

- **Question:** is there independent sub-arcsecond 3–5 µm imaging?
- **Checks:** validation.txt agrees with the README: 0 rows with positive controls (20, 15, 5), MAST 206 rows in GALEX/HLSP/PS1/SDSS/TESS with no JWST, ESO 68 rows including 56 distinct public VISIR B10.7 frames with no NACO, a VISIR FITS file with three 1024×512 extensions, and the Gemini/UKIDSS access failures. The query URLs encode the stated boxes and radii.
- **Not checkable:** the raw responses (`../raw/*`, hashed in SHA256SUMS) were not staged, so check.py cannot run.
- **Caveats:** Keck controls use `TOP 20` and SIA uses `MAXREC=15`, so control "hits" equal to those caps show only that the queries work, not completeness. The "no coverage" result is an archive-metadata snapshot with several archives unreachable. The README states this ("prevent an absolute exclusion"). The VISIR frames are at 10.7 µm and were not reduced.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

`SHA256SUMS`: 58 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
