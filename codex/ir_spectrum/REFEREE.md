# Referee report: ir_spectrum

**Verdict: PASS-WITH-NOTES**

**Question.** In SPHEREx D6 images, does Hestia-2's 4.4–5.0 µm photocentre sit on Gaia's predicted position (vs a fixed 2010 source supplying half the light), and does its red/blue signal ratio exceed the frozen 1.18 tilt threshold?

**Headline.** D6 photocentre is on the stellar side (PSF: along +0.004″, across +0.047″; Gaussian −0.054″) vs −0.80 to −0.86″ predicted for a half-light stationary source; red/blue ratio 1.140 (< 1.18 threshold, > all 95 controls ≤1.097) so no positive colour classification; tests one blend geometry only

**Numbers rerun.** `gates.py field/open`, `power.py` and 2 of 4 `tests.py` could NOT run: field.npz (peer-star stamps) is not shipped. Recomputed from outer/holdout_measurements.csv (92 rows): season-median-then-across-season along/across = +0.0037/+0.0470″ (PSF) and −0.0544/+0.0961″ (Gaussian), exact match to README; season counts 17/13/16 = 46 frames; seasonal ratios 1.125/1.135/1.106 and pooled 1.140 present in holdout_seasons/summary.csv (my own bin cut gave 1.135, bin definition not reproduced exactly). gate.csv: 95 stars, p90 along 0.165/0.189″, false rates 2/95, 1/95, half-shift recovery 0.9768; color_gate deviation90 0.0493, injected recovery 1.

**Referee notes.** Honest about the failed first trial (3/43 misclassified, p90 0.407″ > 0.40″) and a second trial re-designed after seeing it with the same archive (not independent). The headline is a position-consistency statement, not co-motion proof: aligned 1.65″ blends are detected, but random-angle blends only 33%, 0.5″ separations ~0–2%, and a common −0.5″ distortion causes 87–99.9% false flags. The 0.058″ model difference warns against reading small digits. Colour test has low power (equal-share 450 K component recovered 94%, 600 K 20%, 800 K 2%); controls not spectral-type matched. Peer/control gates are shipped outputs, not rerun.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `control_measurements.csv` | 546332 | `6b3100554a4e29527af5ccb560933c4b5f2615a3e21d2d81c59ea806e9792267` | over 500 KB |
| `field.npz` | 2426352 | `83dd8af44e484e7622f6f3ba94bb74a13a41bf4cf782ad2b44e6e221642e12b7` | array file; only one .npz/.npy per study is staged |
| `outer/control_measurements.csv` | 1732458 | `3ba82227e3d104a317d05c3c105d7b7cebe12074ded5eaf7b0182c65ab6e26b8` | over 500 KB |
| `outer/field.csv` | 1501937 | `a538f5dce316eb90b5616af9cb5aa31987eefd1ac9e9fac995899666b7e7ed8e` | over 500 KB |
| `outer/field.npz` | 7883761 | `f6fa0f1a9d1612d2a8e1e81b81796b70bd3b31f38fff610b99fd055882eeaacc` | array file; only one .npz/.npy per study is staged |

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `control_measurements.csv` | 546332 | 6b3100554a4e29527af5ccb560933c4b5f2615a3e21d2d81c59ea806e9792267 | bundle |
| `field.npz` | 2426352 | 83dd8af44e484e7622f6f3ba94bb74a13a41bf4cf782ad2b44e6e221642e12b7 | bundle |
| `outer/control_measurements.csv` | 1732458 | 3ba82227e3d104a317d05c3c105d7b7cebe12074ded5eaf7b0182c65ab6e26b8 | bundle |
| `outer/field.csv` | 1501937 | a538f5dce316eb90b5616af9cb5aa31987eefd1ac9e9fac995899666b7e7ed8e | bundle |
| `outer/field.npz` | 7883761 | f6fa0f1a9d1612d2a8e1e81b81796b70bd3b31f38fff610b99fd055882eeaacc | bundle |

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
