# Repeated field controls support a 50 mas noise scale only after local correction

There are **128 comparison sources with 17 paired visits each** over at least 10.5 years. The named candidate was excluded before numeric parsing. Of 131 IDs in the motion reference list, 130 remained after exclusion and two had only 10 or 11 pairs. The color table repeats all 4,352 retained band measurements. It is not independent evidence. Only six sources move ≥80 mas/year. None passed the red-variability cut. **A false-positive rate for genuinely red variables cannot be measured here.**

## Empirical precision

Each star's reference position follows its Gaia proper motion. I removed an intercept and time trend within each scan direction. For the corrected estimates, I first subtracted the same-visit median position deviation of the other 127 controls and divided fluxes by their median relative change. The noise estimate pools residual variance across east and north, with 13 degrees of freedom per coordinate. It measures repeatability conditional on this calibration. It does not include absolute registration, matching failures or departures absorbed by those trends.

| Statistic | W1 | W2 |
|---|---:|---:|
| Raw median scatter per axis | 76.80 mas | 53.33 mas |
| Corrected median scatter per axis | 21.63 mas | 41.48 mas |
| Corrected robust median | 21.49 mas | 41.16 mas |
| Corrected central 80% across stars | 16.01–29.57 mas | 21.10–79.73 mas |
| Median gap between scan intercepts, raw → corrected | 435.23 → 17.94 mas | 174.17 → 28.42 mas |
| Corrected count ≤50 mas | 128 | 80 |
| Corrected count ≤20 mas | 46 | 11 |
| Corrected count ≤10 mas | 0 | 0 |

The corrected W2 median is 19.95 mas at W2 brighter than 10.5, 26.98 mas at 10.5–11.5, and 55.01 mas at 11.5 or fainter. Using a separate bank of 64 controls per half of the sample yielded 41.53 mas overall. A 50 mas assumption is reasonable for the corrected field median, too optimistic for 48 controls and unsupported as a constant error model. The 10 mas precision needed in the prior midpoint-crossing example was not achieved by any comparison source.

## Flux-dependent shifts by scan direction

For each source, band pair and direction, I regressed detrended position on detrended flux scaled to unit RMS. Values are median (east, north) in mas per **one observed within-scan flux RMS**. They cannot be scaled directly to a 10% physical brightness excursion. Median corrected W2 fractional RMS was 1.18%, and no control reached 8%.

| Flux predicts position | Raw forward | Raw reverse | Corrected forward | Corrected reverse |
|---|---:|---:|---:|---:|
| W1 → W2 | (−9.83, 15.25) | (11.03, −10.79) | (0.06, 1.94) | (−0.74, −2.02) |
| W2 → W2 | (−10.21, 16.11) | (7.85, −7.87) | (−0.33, 1.68) | (−2.10, −0.64) |

The largest absolute field median across 16 scan-even and scan-odd components dropped from 19.98 to 2.66 mas. On corrected data, the prespecified within-scan shuffle gave p=0.0546 and source sign flips gave p=0.0614. Neither establishes that biases vanish. The 95th percentile of individual forward W1 → W2 fitted vector lengths was still 50.52 mas, including statistical noise.

**Dependence matters.** In a post-hoc attack, applying the same calendar permutation to all sources changed the raw p-value from 0.0002 to 0.402. The corrected result gave p=0.0732 under shared permutations and p=0.0278 under only 72 shared circular shifts including identity. These tests assume different exchangeability structures. Shared seasonal artifacts and the short series make significance fragile. The raw direction reversal is descriptive. The controls cannot separate centroid noise, calibration drift, and intrinsic variability.

## Synthetic stress tests on empirical residuals

I overlaid 100 independent red light curves on each corrected W2 centroid residual series. The light curves have simultaneous RMS amplitudes 0.06 and 0.12 on mean fluxes 1.30 and 1.22 in common units. A stationary source moves −100 mas/year relative to the star, with uniform position angle at midpoint. The prior exploratory C statistic tests W2 flux times centroid against W1 flux and its time interaction. It requires a formal improvement ≥20 across two axes and a residual-variance F tail ≤0.001 on either axis. Independent Gaussian preflight passed before field extraction.

| Case | Flags among selected | Source-bootstrap 95% interval |
|---|---:|---:|
| Stationary, midpoint crossing | 11.03% | 8.19–14.25% |
| Stationary, 0.5″ offset | 41.38% | 35.13–47.54% |
| Stationary, 1″ offset | 74.79% | 69.26–80.00% |
| Stationary, 1.25″ offset | 84.93% | 80.76–88.71% |
| Stationary, 2″ offset | 97.63% | 96.50–98.60% |
| Scrambled moments | 0.26% | 0.18–0.34% |
| Shared 100 mas RMS flux-linked bias | 76.77% | 71.18–81.92% |
| Reversing 100 mas bias | 0.41% | 0.30–0.52% |

Co-located injections gave 0 flags among 12,775 selected curves. Reusing the same 128 histories and generating independent fluxes erases original flux-error covariance. The zero-width bootstrap interval in that row is degenerate. Matching was held fixed, noise was estimated from the same histories, and the bootstrap cannot capture shared field errors. The overlays estimate conditional sensitivity only. No target was tested.

## What would resolve the gap

With zero false flags, the one-sided 95% binomial upper limit is 1−0.05^(1/n). A limit below 1% requires **299 independent confirmed red-variable negatives**, or 5,083 paired visits and 10,166 band measurements at this cadence. Below 0.1% requires 2,995 sources. These are optimistic lower bounds. The current sample supplies zero qualifying variables. More epochs of these quiet stars cannot fill the missing control class. Use independent fields, matched brightness, color, variability amplitude and proper motion, external high-resolution evidence of source identity, scan metadata and simultaneous positions and fluxes including failed matches. Further anonymous catalog rows alone cannot supply independent source labels.

## Reproduce

The [frozen plan](PLAN.md) was committed at 7a5ccd6. The flux unit label was corrected to μJy before measurement. Analysis code was locked at 54e2565 before control extraction. The later calendar and half-sample checks are in adversary.py. Run `./run.sh` with Python 3.13 and NumPy 2.5.5, optionally setting PYTHON to an interpreter path. All inputs for replay are local. For a fresh Git checkout use `git clone --no-local . ../check`, then run the script there and `git diff --exit-code -- results`. To reconstruct the control excerpt optionally run `python3 prepare.py /path/to/alien-life` with the original motion and color folders. Input hashes are in [provenance](provenance.txt).

[Precision](results/precision.csv) · [Directions and rank checks](results/bias.csv) · [Global tests](results/global.csv) · [Calendar attacks](results/calendar.csv) · [Empirical overlays](results/overlay.csv) · [Required sample](results/required.csv)
