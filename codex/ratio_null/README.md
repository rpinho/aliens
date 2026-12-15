# How surprising is the 5:2 ratio?

**The ratio was noticed after looking at the tracks.** In a simulation of unrelated smooth interferers with independent curvature, 295 of 32,768 pairs (0.90%) agreed this closely with a preselected 5:2 ratio. Allowing any of 25 small fractions raised that to **7,731 pairs (23.59%)**. The simulation frequency depends on which comparisons were available. We do not know the actual selection process or the population distribution of unrelated drifts.

The six earlier and three on-target peaks span 3,786 seconds. MLc3 moves 74 channels and MLc8 moves 185, an exact endpoint ratio of 2.5. Their interior data need 3/7 of a channel of allowed error per series to agree with that ratio at every point, after fitting one intercept. When independent tracks are constrained to the same two endpoint shifts, **58.10%** of simulated pairs agree at least that well. The interior shape offers limited additional discrimination in this model. No later scan measurements enter the analysis.

## What counts as close?

For shifts x and y, a positive ratio r passes at tolerance u if all values of y − r x lie within (1 + r) u of some common intercept. This is equivalent to a total range at most 2(1 + r) u. We searched reduced positive fractions from 1 to 4. Restricting the numerator to 5, 10 or 20 gives 9, 25 or 98 fractions. In the main unrelated model, the corresponding rates were 9.19%, 23.59% and 45.26%. Allowing either the earlier six or the full nine scans increased the 25-fraction result to 78.44%. The six-point test has a shorter baseline. No trial choosing other pairs of candidates is modeled.

| Track model | Fixed 5:2 | Any of 25 fractions |
|---|---:|---:|
| Independent smooth curvature, 1 bin SD | 0.90% | 23.59% |
| Independent smooth curvature, 2 bins SD | 0.57% | 13.01% |
| Independent straight tracks | 2.02% | 49.06% |
| Independent 1-bin curvature with 0.4-bin jitter | 0.27% | 7.18% |
| Shared fractional change in rate | 2.09% | 48.65% |
| Shared additive change plus small differences | 1.51% | 39.72% |

Each row uses 32,768 pairs. The primary 23.59% estimate has a Monte Carlo standard error of about 0.23 percentage points. The [post hoc stress](STRESS.md) matched curvature scales to these data and varied the slope interval. Between 14.77% and 24.97% met the 25-fraction criterion. These scenarios use illustrative smooth quadratic curves and channel rounding. Frequency extraction, peak blending, cadence selection, hardware differences and terrestrial transmitter populations can change the rates. A shared trend can arise from a shared time dependence. These calculations cannot identify a source or assign a calibrated probability to a common emitter.

## Reproduce

Run `sh replay.sh` with Python and NumPy. [Nine paired inputs](input.json) come from the earlier MLc3 control's records and MLc8 peak list. The optional extract.py uses only the selected scan IDs and three target entries in those local files. Channel width is 2.835503418452676 Hz and equal scan durations cancel in time differences. A first parser assumed integer scan identifiers. The corrected parser verifies filename suffixes and exact scan IDs. [Plan](PLAN.md) · [Simulation results](sensitivity.csv) · [Additional checks](STRESS.txt).

Controls recover 4,096 planted pairs under half-channel rounding and accept zero time-shuffled pairs. A pairwise-difference formula checks 401,408 score computations. Direct interval intersections cross-check all 131,072 post hoc pairs without the primary speed optimization.
