# A good fit to the nine peaks loses the trail later

A reflected-frequency model predicts excess power in each intervening comparison scan. Its best fit to the nine earlier and on-target peaks lands on below-median power in **all six subsequent scans**. A straight line catches strong power in scans 39 and 40, then loses it. Neither result identifies the source or establishes frequency inversion.

| Frozen prediction from scans 27–33, 35 and 37 | Comparison scans 34, 36, 38 | Later scans 39–44 |
|---|---:|---:|
| Minimum worst error under inversion | 5.95 | −1.75 |
| Median schedule over compatible inverted directions | 5.88 | −0.93 |
| Least squares line through the nine peaks | 2.57 | 4.70 |

Scores measure pooled three-channel power relative to 3,010 displaced frequencies in units of scaled median absolute deviation. The screen requires a score above four, at most 15 offsets as strong, and positive power relative to controls in at least two thirds of scans. These scores have no Gaussian significance interpretation. [Plan](PLAN.md) and [frozen schedules](forecast.txt) preceded rescoring. Prior [comparison results](../mlc8/README.md) and [geometric checks](../allsky/README.md) were known, so this is a retrospective test. We neither fit nor chose directions using the nine evaluation scans.

## What can break the comparison

- The model assumes one stable tone, the same emitter across pointings, inversion about 1725.5859375 MHz, an exact reference peak at scan 33 and a distant direction above the horizon. Source drift, switching emitters and even small channel assignment errors violate this model. No direct [counterpart](../radiostability/README.md) establishes this particular reflection.
- A constrained numerical fit using first-order observer velocities reproduces the geometric minimum of 3.14718 Hz. Allowing two channels instead admits 11,452 of 4,194,304 spiral directions. Their predicted frequencies span 65 Hz by scan 44. The preselected 716-direction sample passes in 678 comparison tests, 12 later tests and only two jointly. The [post-hoc full grid](census.txt) yields 10,822 comparison passes, 204 later passes and 31 joint passes among 11,452. A second calculation reproduces all three counts and [drops scans 39 and 40](tail.txt). Zero of the 11,452 sampled directions clear the screen on scans 41–44 alone, with a maximum score of 1.74. This split is exploratory and a four-scan pool has reduced sensitivity. The paths share power cells. Counts describe a discretization, never odds of an origin. The median trajectory need not correspond to one physical direction.
- The two main forecasts share 66 of 144 comparison cells and zero of 288 later cells. With one channel neither clears either screen. With five both clear the comparison screen. In the late group, 39 of 720 scan-order permutations equal or beat the straight line. Removing scans 39 and 40 drops that score to −0.30. The analogous inverted score is −1.62. An intermittent transmitter could disappear during this period.
- Displaced controls can include unrelated features and have no guarantee of exchangeability. In idealized noise, +1 insertions pass only 2,162 of 4,096 three-scan tests and 3,779 of 4,096 six-scan tests. A missed signal is possible. In follow-up checks on translated real spectra, +3 insertions pass 16,384 of 16,384 trials using reduced 63-offset controls. A within-scan shuffle retains 18–21% of planted cells and yields up to 1,509 of 4,096 spurious passes. That broke the first shuffle check. An eight-row rotation with verified disjoint cells gives five total passes with or without insertions. The tests assess the scoring code, without modeling real telescope response.

## Replay

Use Python 3.13.17 with NumPy 2.5.5, SciPy 1.18.1 and Astropy 8.0.3, with the [mlc8 archive](../mlc8/README.md) adjacent. Run `sh replay.sh` to regenerate the local tracks and compare [predictions](forecast.txt), [scores](results.txt) and [post-hoc checks](stress.txt). Use `FULL=1 sh replay.sh` to also recalculate the entire directional grid. Run `python3 -B tail.py` after either replay to check the four-scan split. The estimates depend on the archived Green Bank midpoints and row cadence. The replay checks individual spectrum hashes. Small last-digit differences may occur on other architectures.
