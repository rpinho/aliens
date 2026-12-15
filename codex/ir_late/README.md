# Hestia-2 · W2 imaging extends the measured baseline to January 2024

**The 4.6 μm center of light moved at 103.15 mas/year along Gaia's predicted direction, compared with 104.31 mas/year for the star.** A second method gave 103.37 mas/year. The 13.95-year trend disfavors a simple model in which a stationary source contributes a constant half of the light. Angular agreement alone cannot establish a physical association, identify the emitter or attribute the excess to technology.

The earlier unWISE analysis ended in August 2020. Here 44 accepted W2 exposures in seven previously unused positional visits extend coverage from January 2021 through January 2024. Another 27 accepted frames in 2010 and 2014 supply the early baseline. Earlier work used overlapping early imaging and had already examined later brightness. This is an exploratory extension with fresh late positions. It does not independently replicate every epoch. All measurements here use W2 detector intensities alone. The star is Gaia DR3 5628404318169472.

| Fitted quantity | Gaussian position and fitted trend | Windowed moment and median long-baseline trend |
|---|---:|---:|
| Visits / frames | 11 / 71 | 11 / 71 |
| Projected trend | 103.15 mas/yr | 103.37 mas/yr |
| Perpendicular component | +5.28 mas/yr | +4.52 mas/yr |
| Fraction of Gaia motion | 98.89% | 99.10% |
| Difference from constant half-speed | +51.00 mas/yr | +51.21 mas/yr |
| 90th percentile absolute trend error in 67 controls | 7.73 mas/yr | 8.63 mas/yr |
| Largest absolute control error | 16.59 mas/yr | 21.85 mas/yr |

[Trend results](holdout_stars.csv) · [Monthly positions](holdout_months.csv) · [Diagnostics](diagnostics.csv) · [References](validation_stars.csv) · [Archive metadata](routes.md)

### Why two earlier analyses failed

1. The [initial endpoint plan](PLAN.md) required all 49 fitting pixels finite. About 4.66% of comparison pixels were missing. No control met the endpoint requirements after calibration. That result is retained in original/.
2. A [masked fit](MASKED.md) required a finite central 3×3 and ≥39 of 49 valid pixels. It produced 42 comparison stars with both January endpoints. Sign scrambling gave 230 and 117 false half-speed classifications per 10,000, failing the 1% ceiling. The largest excursions came from sparse, low-signal three-frame months. **No target endpoint comparison was performed.** Both failures preceded target extraction.
3. The [final validation plan](VALIDATION.md) tested an independently frozen multi-visit trend on 883 previously unused Gaia sources from the same field. Of these, 443 met brightness, isolation and proper-motion requirements and 67 met temporal coverage and signal cuts. The earlier 130 controls and the target were excluded from this bank. Both methods passed before any target stamp was extracted. The redesign uses disjoint source IDs, though detector exposures and possible field systematics are shared with the failed test.

### Calibration and scope

A static Gaia 2016 position determined the center of each 11×11 cutout. Fitted detector coordinates could move freely within 1.5 pixels of the central pixel. Each frame's local reference shift was the median measured offset of other stars after accounting for their Gaia motion. Position fitting used the FITS distortion model. Median positions were retained for visits with at least two frames. The first estimator used a common linear trend with separate scan-direction intercepts. The second took median same-direction secants separated by ≥5 years. Both see the same images. No target measurement was used to calibrate any reference. The minimum monthly median reference count for the target was 24.

In 5,000 full-motion and 5,000 half-motion synthetic pairs per masking condition, Gaussian fits classified all correctly. With real missing-pixel masks the windowed moment falsely flagged 41 of 5,000 full-speed pairs and recovered 4,997 of 5,000 half-speed pairs. In the independent real controls, zero of 67 were falsely labeled half-speed. If these were independent draws from the relevant population, zero of 67 allows a one-sided 95% upper rate of **4.37%**. Repeated draws from these same errors cannot demonstrate a population error rate below 1%. Only 13 controls had peak signal-to-noise at least as high as the target. The 5.28 mas/yr perpendicular signal was equaled or exceeded in magnitude by 15 controls.

[Masked image tests](mock_masked.csv) · [Failed endpoint resampling](resampling.csv) · [Independent calibration gates](validation_gates.csv) · [Trend resampling](validation_mocks.csv)

The fitted fraction is a ratio of motions, not an estimate of the stellar fraction of light. A varying blend can trace the same path. Two fixed emitters straddling the entire path can exchange flux in proportion to position, keeping their first moment exactly on the star. A source-specific calibration shift could also mimic a drift. The tests do not exhaust blended point-spread functions, saturation, unmodeled parallax, unseen neighbors, time-varying backgrounds, pixel flagging or correlated errors. We used intensity pixels and finite-pixel screening, without a separate artifact bitmask fit. The Gaia comparison sample is limited to bright sources with measured motions and suitable quality.

### Independent longer-wavelength coverage

IRSA's [SPHEREx SIA2 service](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-access/) returned 75 DR1 and 39 QR3 image footprints from August 2025 to September 2026 in the 4.4–4.8 μm overlap query. The Gaia-propagated position falls inside all 114 footprints. Of these, 56 have detector-wide band limits spanning 4.6 μm. The wavelength sampled at that exact pixel varies within the detector. These [metadata](spherex_coverage.csv) establish coverage only. [Forced photometry](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/sp.html) inherits its input position and cannot itself verify a centroid.

### Reproduction

Run `./run.sh` in a working copy with Python 3.13 and [requirements.txt](requirements.txt). Set PYTHON to an interpreter path if needed. It rebuilds the measurements and control gates from detector stamps, headers, Gaia inputs and metadata offline. Run `python3 -B replay_original.py` separately to reproduce the initial failure. The original target endpoint procedure is disabled by its failed gates. For independent re-extraction from the [public frame list](images.json), use `python3 -B fetch.py ../images` (approximately 473 MiB), `python3 -B measure.py controls ../images`, `python3 -B validation.py controls ../images`, then `python3 -B validation.py open ../images`. Only that last command regenerates the target cutouts, after rechecking the final controls. Original archive queries, ancillary coverage and source attribution are documented in [routes.md](routes.md).
