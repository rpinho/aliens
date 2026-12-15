# Bright peaks sometimes jump between 18-second samples

The [nearby drifting feature](../radiostability/README.md) has 238 strong measurements in 288 integrations. Of 209 adjacent strong pairs, **seven moved by more than four channels in one sample**. The third on-star scan ends with a jump of 13 channels, about 37 Hz. Six of the seven changes also appear at the same row in a separate single-channel measurement. All seven are toward higher frequency. This could reflect a changing frequency or a shift in which feature dominates. The data cannot establish a discontinuity in a physical source.

| Scan | After row, starting at one | Three-bin peak change in channels | Single-bin change |
|---|---:|---:|---:|
| 27 | 6 | −12 | −1 |
| 32 | 3 | −9 | −8 |
| 36 | 6 | −6 | −6 |
| 37 | 15 | −13 | −13 |
| 41 | 2 | −11 | −11 |
| 41 | 13 | −10 | −10 |
| 42 | 10 | −12 | −11 |

A lower index means higher frequency. In 237 of 238 strong integrations the two measurements agree to within two bins. Scan 27 illustrates the exception. A secondary peak passed the threshold in the row before that transition. The single-channel estimator found eight jumps in total. Sixteen scans have ten or more strong rows. A robust straight line gives a median absolute residual no larger than two channels in 14, but fits every strong row that closely in only six. Ordinary least squares gives 13 and seven respectively.

## What carries over to the next observation?

The robust slope misses the next usable scan center by a median of 6.76 channels. A fixed 0.14 Hz/s slope misses by 5.64 and a flat path by 27.34. Of 4,096 rate permutations, 337 perform at least as well as the fitted slopes. None of the 4,096 randomized scan orders do. The rate advantage changes sign at threshold five. The centers were measured inside windows selected after viewing scan peaks. These are descriptive comparisons, with no independent discovery claim.

The 4,096 smooth-line examples with subchannel rounding gave no jumps. In 4,096 examples two lines separated by ten bins abruptly exchange relative brightness while both frequencies remain smooth. All appeared to jump and none had a visible secondary above the threshold. This is a specific counterexample to attributing jumps to the emitter. Bright artificial lines in white noise do not calibrate errors for this telescope. For scrambled trajectories 384 of 4,096 still fit within two channels at every point.

## Replay

Run `python3 -B sub.py` using NumPy 2.5.5 and the neighboring mlc8 and radiostability folders. Compare output against [result.txt](result.txt). The [initial plan](PLAN.md) specifies thresholds. [Additional checks](EXTRA.md) examine simulated transitions. Row labels 99 denote weak samples. The tests retain both lists of peak changes to guard against mistaking smoothing for evidence of an independent event.
