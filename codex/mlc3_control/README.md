# A 5:2 frequency match fails its next six scans

**The apparent relation between MLc3 and MLc8 did not predict the later MLc8 spectra.** Both earlier fits are consistent with drifting interference. No transmitter has been identified.

MLc3 and MLc8 appeared at different frequencies during the same Green Bank session. The original [MLc3 record](https://github.com/rpinho/breakthrough-listen-soi-rfi-battery-2026/blob/d3516ca513014578ca03a418d3cdd929ca8ec218/results/cand/MLc3.json) already tested all six earlier and six later scans. The earlier six had strong peaks. Four later peaks had compatible drift rates and two did not. MLc3 already carried an interference verdict.

## A straight forecast can miss a known control

A line through the six early MLc3 peak frequencies has slope +0.05386 Hz/s. Projected onto the [Ma et al. spectrum cutout](https://github.com/PetchMa/ML_GBT_SETI/blob/5f9c006a2960683969d9face28119af4d5b410b5/data_archive/top_8_data.pkl), its three-bin comparison score on other stars was 4.31. No frequency shift among 498 controls tied. Clipping reduces it to 3.59, and a one-bin test reduces it to 0.49. The frequency forecast misses every one of the six later T4 peaks by more than two channels. One channel spans 2.84 Hz.

A line through the three intervening target-star peaks has slope +0.05791 Hz/s. Its comparison score on the three other stars is 10.67 with zero ties. It projects within two channels of four later peaks. A quiet extrapolation cannot by itself show that interference disappeared. The later values are selected local maxima, with gaps in the observations and no way to establish a continuous source. These comparisons were designed after seeing the individual historical frequencies.

## A possible frequency relationship

Across six early and three on-star scans, the two peak tracks shift by 74 and 185 channels. Fitting MLc8 shifts against MLc3 gives 2.49905. A 5:2 ratio with a fitted intercept is feasible if each peak can shift by 0.429 of one bin. Under half-bin uncertainty the feasible slopes span 2.475–2.519. Equal fractional change at both absolute frequencies would imply 1.276, requiring about 20 bins per peak. Neither a physical clock model nor a transmitter has been identified. The 5:2 idea was selected after seeing both slopes. Any pair of nearly straight tracks can look proportional. The data do not establish harmonics.

## Six later scans

The [locked prediction](forecast.json) transferred the individual later MLc3 peaks and drift rates to the MLc8 band. We knew those MLc3 measurements before the test. The repeated scans share telescope conditions. The comparison is exploratory.

| Three-channel forecast | Pooled score | Clipped score | Frequency shifts at least as strong out of 3,010 | Scan orders at least as strong out of 720 | Median miss, bins |
|---|---:|---:|---:|---:|---:|
| Fixed 5:2 | 0.604 | 0.696 | 822 | 419 | 23.00 |
| Early MLc8 line | 2.591 | 2.452 | 19 | 38 | 5.37 |
| On-star MLc8 line | 1.015 | 1.049 | 462 | 277 | 17.00 |

No line passed the score threshold of four. Selecting the four scans with compatible MLc3 drift rates gave −0.281 for the same 5:2 rule. Of the 192 tested channels there, 117 also enter the on-star forecast. Even a positive result would have required checking how much the two models share. With a fixed intercept and half a bin of rounding error on each axis, allowed midpoint disagreement is 0.5 + 2.5 × 0.5 = 1.75 bins. The six observed absolute differences ranged from 6.5 to 335 bins. These are [window maxima](late_check.txt). Some can be unrelated lines or noise. See [all tests](late.json), [overlap](overlap.txt) and [control simulations](../ratio_null/README.md).

The [post hoc comparison](OFFPLAN.md) on the three intervening off-star scans illustrates the overlap problem. Projecting the fitted on-star MLc3 line across bands yielded 6.26 against 6.31 for the on-star MLc8 fit. These two predictions shared 133 of 144 frequency samples. The separately chosen peak positions differed from the cross-band prediction by 0.5, −16 and −505.5 channels. The weak MLc8 maxima are poor anchors. [OFF measurements](off.txt)

[Injection checks](validation.txt) recovered 2,048 of 2,048 strong planted tracks with raw and clipped tests. No shifted track passed both, and 11 of 2,048 noise draws did. Permuting scan labels can leave correct labels in place. This allowed 592 of 2,048 random shuffles to pass both tests, and even a fixed rearrangement with no correct positions passed 34 times. The thresholds alone cannot establish a common cause. An independent convolution reproduced all twelve cross-band scores and shift ranks and both permutation counts. The regression checks cover axis centering of the shorter cutout and rounding to the nearest even channel at ties.

## Reproduction

Run `sh verify.sh` with Python 3.12, NumPy 2.5.5, SciPy, shasum and the adjacent mlc8_curve folder containing headers.json and late.npz. Alternatively pass the original 18-scan cache directory as an argument. No network access is required. The original cutout came from the existing Ma archive cache by hash-pinned non-executing byte extraction. The Git object identifier for the historical JSON is checked before analysis. The nine MLc8 bins come from the adjacent [MLc8 late training audit](../mlc8_late/PRELIMINARY.txt). The T4 measurements use scan-midpoint frequencies. Do not substitute the lower-precision or differently timestamped labels. The scorecard and individual historical peak amplitudes differ slightly. This analysis uses the individual record consistently.

All 2,048 reduced-width planted tests passed. The shifted controls and reversed shifted controls had zero passes and noise had three. A separate convolution-based calculation reproduced the four primary scores. Independent linear programming and pairwise inequalities give the same slope intervals. No formal significance attaches to the 720 permutations of ordered frequency values. [Control design](PLAN.md) · [Cross-band design](RATIO.md) · [Scores](scores.json) · [Feasibility](ratio.txt) · [Frozen late test](LATE.md)
