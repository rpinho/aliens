# The four late scans have power at a different frequency

**A signal as strong as the average seen on scans 39–40 would usually be easy to detect in 41–44 if it stayed on the same forecast.** The nine-peak straight-line forecast scored −0.30 on all four later scans pooled. The strongest nearby peaks instead fall 5, 10, 14 and 18 channels away at progressively lower frequencies. We noticed this pattern after looking at the data. It cannot establish a shared source, a celestial signal or a change in a transmitter.

## Sensitivity on the original straight line

We measured a seven-channel mean profile on scans 39–40, including its measurement noise. We inserted copies scaled to the local row median at 3,010 frequency displacements in the actual late scans. Common displacements preserve correlated noise and within-scan time structure. The three-channel statistic uses a fixed control population. It requires a scaled score above four, no more than 15 controls as strong and a positive excess in at least two thirds of scans. The numbers are descriptive, without a Gaussian or independent-trial interpretation.

| Strength relative to measured 39–40 mean | Passes in 3,010 | Passes in nearest 32 | Median scaled score |
|---|---:|---:|---:|
| No insertion | 0 | 0 | 0.00 |
| Quarter | 526 | 5 | 3.02 |
| Half | 2,967 | 31 | 6.05 |
| Full | 3,010 | 32 | 12.10 |
| Double | 3,010 | 32 | 24.19 |

- With full strength, individual scans 41 through 44 returned 2,937, 2,945, 2,968 and 2,942 passes. The earlier scans 33–36 gave median pooled score 12.28 at matched displacements. One channel instead of three gave 2,615 passes on 41–44. A two-channel mismatch yielded 2,794 or 3,009 depending on sign. [Complete sweep](sweep.csv) includes other profiles, raw-unit transfer, clipping negative components, widths, center injections, controls, and both forecasts.
- The header fields differ only in time, target and coordinates. Every sample is positive and finite. The late scans show median-based row noise of 10.04–10.07% and adjacent-channel correlation between 0.001 and 0.045 near the forecast. The local scaled absolute deviation is 0.983–1.010. There is no obvious broad loss of sensitivity. [Header and noise checks](audit.txt) cannot exclude narrow filtering, changing antenna response, intermittent emission or drift.
- Scan 39 and later scans 41 and 43 all point to HIP66459. Its scan 39 profile alone yielded 3,010 passes on the latter pair, against actual score 0.018. Fresh random location tests recovered 8,192 of 8,192 full copies. Circularly shifting the prediction by eight rows left five passes both before and after injection. Random shuffling leaked planted cells and produced 1,897 passes. Raw array additions reproduced the primary table. Recalculating the row normalization changed none of 39 checks. [Checks](checks.txt) include four-row block resampling, which cannot resolve the uncertainty of selecting two particular scans.

## Exploratory frequency search

After the original forecast failed we searched ±128 channels in each scan. The three-channel peak scores were 4.27, 4.85, 9.76 and 5.33. Offsets of +5, +10, +14 and +18 bins correspond to about −14, −28, −40 and −51 Hz. The post-hoc fitted drift is +0.10644 Hz/s. Repeating the search on even and odd rows gave offsets 6/10/14/18 and 5/11/14/18. Fitting only three offsets at a time and testing the remaining scan gave a total standardized row sum 197.64. Reversing the trend gave 43.62, also above every one of 46 translated intervals, which weakens reliance on the rank alone.

No translated control of 4,096 or separately shifted control of 4,096 matched the observed maximum fit error and weakest peak height jointly. These windows overlap extensively. Planted offsets at +3 units per row recovered in 4,096 and 4,095 cases within one bin. The [diagnostic](offset.txt) is retrospective and follows previous model searches. A new time interval is needed for a genuine forecast.

### Reproduction

Run `sh replay.sh` with Python 3.13 and NumPy 2.5.5 beside the [mlc8 spectra](../mlc8/README.md). [Archived bins](bins.txt) are zero-relative to the center channel of those extracts, in 18 rows each for line then inversion from [radiohold](../radiohold/README.md). [Plan](PLAN.md), [follow-up](CHECK.md) and [post-search diagnostics](OFFSET.md) separate the successive decisions. For the exploratory residual use the exact coefficients and independent scalar checks in [offset.py](offset.py). Round the original line and the time-dependent residual separately before adding the two channel indices. No later scans were used.
