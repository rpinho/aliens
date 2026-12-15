# Could a steadily drifting transmitter explain the three visits?

**For the candidate near HIP 116215, even a transmitter drifting at a constant rate misses the middle observation.** Using the first and last visits to predict the middle one, the frequency was about 19 Hz lower than a straight line predicts. Earth’s motion can account for at most 2.81 Hz of that bend from any one fixed direction in this model.

Different ways to locate the peaks give similar answers. Across the three scans, the most favorable direction and linear drift still require at least one measured frequency to move by 6.92 to 7.98 Hz, or about 2.5 to 2.9 frequency channels. If the source is in the direction of HIP 116215 the required adjustment is 8.83 to 9.89 Hz.

This check adds to the [test with the telescope pointed away](../painter/REPORT.md). The evidence favors interference. A transmitter with a changing drift rate, multiple overlapping lines, or inaccurate peak measurements could also produce this discrepancy. The calculation cannot identify a transmitter or determine whether a signal is artificial. The [original observers](https://arxiv.org/html/2412.05786v1) already favored interference. This is an exploratory check on reused observations.

## A test that cancels unknown drift

Use the mean times of scans 38, 40 and 42, which are 697 and 687 seconds apart. Write u for the first interval divided by the total. For any three measurements define B(x) = x₂ − (1 − u)x₁ − ux₃. This is zero for every linear function of time, including any constant plus steady frequency drift.

In the first-order model the observed frequency is a linear trend plus the dot product of observatory velocity with a fixed unit sky direction times 1,814,546,010 Hz divided by light speed. The observatory contribution to the bend is bounded by the length of B(velocity) multiplied by the same factor. The model uses a fixed reference frequency for this small correction. It ignores higher-order Doppler terms and any changes in the transmitter’s acceleration or apparent direction.

If each measured frequency can change by at most e, the bend can change by at most 2e, since the absolute weights sum to two. The minimum necessary error is therefore half the excess over the directional bound. This is attainable for three centers by choosing the sky direction parallel or antiparallel to the velocity bend, then shifting the middle and endpoints in opposite directions until the corrected frequencies lie on a straight line. That construction is checked by the script.

| Peak estimator | Measured bend, Hz | Maximum sky contribution, Hz | Required error at one or more visits, Hz |
|---|---:|---:|---:|
| Three-bin track fit | −18.77 | 2.81 | 7.98 |
| Median of per-row fits | −16.65 | 2.81 | 6.92 |

## Does the result depend on a few bright integrations?

I repeated the calculation at each of the 16 matching integration indices using only the strongest frequency bin within 1,600 Hz of the reference. In 12 triples all three peaks are within three channels of their previously fitted track. Of those 12, all require an adjustment larger than one bin somewhere in the triple, ten require more than two, and eight require more than three. Four other triples have conspicuous unrelated peaks. The [row table](matched.csv) keeps those separate.

The [disjoint triples](disjoint.csv) are an additional stress test. I picked triples with large discrepancies without reusing any integration. Even discarding four arbitrary rows leaves at least one of the first five triples intact, requiring an adjustment above 3.35 channels. This selection deliberately seeks large discrepancies. Neither test estimates a probability. Frequency bins are 2.794 Hz apart and a peak can move by several bins for reasons other than real motion.

## Replay

Run `python3 -B bend.py` with NumPy from this folder. The adjacent painter folder supplies the [data and velocity calculation](../painter/REPORT.md). The [plan](PLAN.md) followed the initial on-source analysis. [Center results](centers.csv)
