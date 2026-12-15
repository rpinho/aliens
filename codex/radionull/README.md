# Frequency forecast on twelve new Green Bank scans

**The forecast missed. The strongest nearby signal is a few channels lower.** The exact path extrapolated from scans 41–44 beat 51.96% of translated frequencies on average, ranking 620th among 3,501. A separate search planned before opening scans 45–56 found a nearby track. In alternating groups of six scans, each group chose exactly the same adjustment to test on the other. The adjusted path beat 87.42% on average, first among 107 search intervals. This identifies a reproducible pattern in these observations. It cannot identify a source, distinguish terrestrial interference from a celestial signal, or establish that earlier and later emissions are the same.

| Locked measurement | Result |
|---|---:|
| Exact forecast, three channels | 0.519551, rank 620/3,501 |
| Scans beating half the translated tracks | 8/12 |
| Wrong scan clocks equaling or beating exact forecast | 1,196/4,096 |
| Exact forecast, widths one and five | 0.504603 and 0.554588 |
| Fitted on odd scans, tested on even | 0.857271 |
| Fitted on even scans, tested on odd | 0.891202 |
| Combined adjusted path, gain over original | +0.354686 |

The [locked plan](PLAN.md) and measurement code were committed before loading these spectra. We used the previous [four-scan residual](../radiopower/README.md), with the original forecast and correction rounded separately. Each row contributes a fractional rank of summed power against nearby translated channels. This limits the weight of unusually bright scans. Primary rank at most three would have probability at most 3/3,501 if every label were exchangeable. The observed rank fails this cut. A first-place secondary interval analogously has a conditional bound of 1/107 under interval exchangeability. The common central rank reference, frequency-dependent noise and interference can violate exchangeability. Neither bound is an unconditional false-alarm rate.

The secondary search tested 625 linear corrections in each interval. Both halves chose +4 at scan 45 and +8 at scan 56, in units of −2.8355 Hz per channel. The individual strongest offsets within 128 bins either way were +2, +4, +4, +6, +6, +6, +6, +7, +7, +6, +5, +5. Each ranked first among 55 local windows. Both halves sample the same telescope and overlap in elapsed time. Their agreement measures interpolation over the same interval. It leaves a fresh extrapolation untested. The secondary comparison uses the original fixed pool of 3,501 frequencies including self matches with half credit. The primary excludes self. Their zero-shift means differ by 0.000006.

## Adversarial checks

Two [preflight simulations](preflight.txt) with 63 competitors returned 8,192 of 8,192 strong artificial signals, 3 noise-only passes and 349 clock-permutation passes. Permutations can retain true timestamps. On real rows both historical mean profiles were recovered in all 3,501 translations at full amplitude. At quarter amplitude, 3,127 of the stronger and 575 of the weaker profile passed. This calibration covers the power, rank and scan-vote gates only. It transfers the central three channels, keeps row scaling fixed and leaves comparison apertures unmodified. It does not model transmission or beam response.

In [follow-up tests](ATTACK.md), none of 4,096 complete reruns for each of broken scan timing, common frequency displacement or independent scan displacements reached the observed adjusted score. All 4,096 planted comparison profiles crossed the score cut of 0.57, with a maximum 0.789. Randomizing row times alone left a median score of 0.678, demonstrating leakage. The 4,096 trials reuse extensively overlapping data. Their maximum values are stress tests only. A scalar implementation checked the winning path and three alternatives.

Run `sh replay.sh` with Python 3.13 and NumPy 2.5.5 alongside [radionext spectra](../radionext/README.md). [Primary log](test.txt) and [stress log](attack.txt) include the spectrum digest and all planned outputs.
