# MLc8 across 18 Green Bank observations

**The predicted signal appears in all three comparison scans taken between the target observations. It does not follow the same straight path through the six later scans.** The result supports the [previous interference classification](../mlc8_context/SOURCES.md). The emitter remains unidentified.

We extracted 16,384 frequency channels from each of 288 integrations. Only three scans of HIP 62207 were used to fit the main line. All three exceeded their twelve competing frequency windows. The fitted rate was +0.14382 Hz/s with a largest midpoint error of 1.81 Hz. Each channel spans 2.84 Hz.

| Test | Scaled power | Shifts at least as strong out of 3,010 |
|---|---:|---:|
| Six preceding scans | 68.78 | 0 |
| Three intervening comparison scans | 6.00 | 0 |
| Six later scans | 1.02 | 462 |

The score compares pooled three-channel power with displaced frequencies. It has no Gaussian significance interpretation. Removing one comparison scan at a time left scores of 4.42–5.46. None of 4,096 time shuffles reached the observed sum. All 2,048 artificial insertions passed, and no corresponding unmodified or scrambled trial passed. The single-channel comparison score of 3.37 missed the predeclared threshold. Earlier power was dominated by one scan and six nearby offsets beat that forecast in a denser test. The [12-scan analysis](../mlc8_gate/README.md) explains this sensitivity.

A [separate linear comparison](../mlc8_late/README.md) and [joint curvature test](../mlc8_curve/README.md) also failed the late forecasts. A diagnostic quadratic fitted only to the three training peaks gave 7.45, driven by the first half of the later group. [Rounding and split tests](../mlc8_bend/README.md) show why that result is inconclusive. A [cross-band relationship](../mlc3_control/README.md) spotted in the early data failed the held-out test.

Run `sh verify.sh` with Python 3.12 and NumPy to repeat all primary tests from the archived extracts. [Plan](PLAN.md) · [Measurements](tests.csv) · [Control results](robustness.json) · [Raw data checks](../mlc8_check/README.md) · [Archive URLs](times.json)
