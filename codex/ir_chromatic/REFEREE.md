# Referee report: ir_chromatic

**Verdict: PASS-WITH-NOTES**

**Question.** Does the SPHEREx D6/D5-minus-D3 centroid shift of Hestia-2 match a fixed 2010-position red source contributing no D3 light (≈1.1″ trailing shift)?

**Headline.** Measured shifts (D6−D3 PSF: along +0.019″, radius 0.109″; D5−D3: −0.047″, 0.105″) are far smaller than the −1.10″/−0.94″ predicted for that specific blend; close or D3-bright contaminants evade the test; no association claimed

**Numbers rerun.** `gate.py field/open`, `injection.py`, one test in `tests.py` could NOT run: field.npz / field_positions.csv (peer-star stamps) are missing. Rechecked from shipped CSVs: holdout_stats.csv east/north = field − peer (e.g. D6 PSF 0.0434−(−0.0633)=0.1068 E, 0.0329−0.0115=0.0214 N); control_stats.csv gives p90 radius 0.2375 (D6 PSF, 95), 0.1880 (D5 PSF, 96), 0.3258 (D6 Gauss), 0.3626 (D5 Gauss, >0.35 → stays closed); 54/95 and 40/96 control radii ≥ target; all match README. Other tests (4 of 5) pass.

**Referee notes.** Peer/field shifts and the injection tables (sensitivity.csv) are shipped outputs, not regenerated here. The conclusion is limited to one geometry (all D6 excess from a source fixed at the 2010 star position, none in D3); README states this and that blends with D3 fraction ≥0.5 or separation ≲0.75″ largely escape (9–55% radial recovery). Target offset is smaller than the 90th-percentile control radius, so the "small shift" is within field noise; the two D6 estimators differ by 0.23″ along track; Gaussian D5 test not usable; per-source −0.6″ calibration shift would defeat the test. Not an association claim, correctly worded.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `field.npz` | 29478348 | `7ce913e8ef265892b0ae3b2c3b2bfb303da394305593dfb5d99a5cc0df59c27c` | array file; only one .npz/.npy per study is staged |
| `field_positions.csv` | 1644089 | `c98753e4798d61f271c457251bf5c427620b8fe4dbb5bb98e102db69f2ead8ed` | over 500 KB |

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `field_positions.csv` | 1644089 | c98753e4798d61f271c457251bf5c427620b8fe4dbb5bb98e102db69f2ead8ed | bundle |

Still excluded: `field.npz` (29.5 MB, over the 25 MB per-file limit) is still left out.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
