# Earth’s motion cannot explain the whole frequency sequence as one steady tone

Even after dropping the weakest apparent discontinuity at scan 36 and allowing the rest frequency to float, **every fixed visible direction misses at least one measured peak by 45.42 Hz or more** on the recorded frequency axis. Reflecting the spectrum about 1725.5859375 MHz reduces that lower bound to 19.87 Hz. Both exceed the two-channel allowance of 5.67 Hz.

This tests whether one steady distant signal in the solar system barycentric frame could produce the chosen peaks through Earth’s motion. It assumes stable receiver calibration, one common direction, and correct association of those peaks. It cannot establish that they belong together or distinguish instrumental interference, a changing oscillator, relative motion or multiple sources.

| Selected midpoint measurements | Recorded sign, worst error Hz | Hypothetical inversion, worst error Hz |
|---|---:|---:|
| All 32, above horizon | 139.75 | 110.31 |
| Exclude 36, above horizon | 45.42 | 19.87 |
| Exclude 34 and 36, above horizon | 45.42 | 19.87 |
| Exclude 36, no horizon check | 19.54 | 19.54 |
| Exclude 36, narrower peak filter, above horizon | 45.78 | 19.77 |
| Only scans 45–57, refit above horizon | 1.61 | 1.61 |

The short final arc by itself fits either sign. The directions that fit the earlier data fail on that arc.

## Extrapolation without refitting

The original [nine-peak test](../radiohold/README.md) anchored changes to scan 33. Among 11,452 compatible inverted directions from that grid, none passed the three-channel power screen on scans 45–57. The largest scaled score was 2.82 against a threshold above four. The original minimum-error forecast scored −0.56. These are scaled powers, without a Gaussian interpretation.

We then [checked between grid points](ENVELOPE.md). Every direction that meets the early two-channel change tolerance and clears the horizon at those nine measurements predicts a recorded frequency **at least 70.04 Hz too high at scan 45 and 188.78 Hz too high at scan 57**. The minimum increases across the 13 measurements. Each bound lets the direction vary between optimizations. We did not require continued visibility. These bounds concern the measured peaks. Power between sampled directions was not exhaustively tested.

If the excess shifts alone came from additional line-of-sight motion at this frequency, their magnitudes would correspond to approximately 12 and 33 m/s at the two endpoints. That conversion provides a scale. It cannot identify a trajectory, an emission process or a moving object. No inversion is known to have occurred.

## Numerical checks

For a unit direction n at epoch i we predict the rest frequency multiplied by one plus the dot product of n with the observer’s barycentric velocity divided by light speed. Each measured frequency and tolerance gives an interval for the rest frequency. All intervals must overlap. Comparing every lower endpoint with every upper endpoint yields linear inequalities in n because all denominators are positive. At each tolerance, we intersect those half-spaces with the unit sphere, adding violated constraints until finding a feasible direction or an empty intersection. We check pole, circle-extremum and two-boundary candidates. Bisection gives the minimum required tolerance. A separate local optimization initialized at the resulting solution and a rotated-coordinate replay agree to 0.0001 Hz on the main sample. Astropy’s independent velocity correction changes residuals at those solutions by under 0.07 Hz.

The fixed-direction projection recovered all 4,096 known synthetic rays within two bins, while all corresponding scrambled or extra-drift trials missed at the original directions. The geometric solver also admitted 64 noisy synthetic tracks and rejected 64 scrambled ones. A deliberately unconstrained affine velocity fit admits all extra-drift controls, exposing the risk of removing physical constraints. The [additional polynomial fits](models.txt) relax the relation between frequency and projected velocity. Ill-conditioned direct columns initially violated monotonicity. The replay uses orthogonal columns and asserts nested residual bounds. Those relaxed fits are numerical diagnostics only.

## Replay

This retrospective [test plan](PLAN.md) followed inspection of all 32 measurements. Run `sh replay.sh` with Python 3.13.17, NumPy 2.5.5, Astropy 8.0.3 and SciPy 1.18.1 beside [radioclock](../radioclock/README.md), [radiohold](../radiohold/README.md), [radioarc](../radioarc/README.md), [mlc8](../mlc8/README.md) and [radionext](../radionext/README.md). Logs cover [geometry](geometry.txt), [model variants](models.txt), [frozen power](frozen.txt) and [continuous angular limits](envelope.txt). The analysis uses the [Green Bank position](../earthradio/README.md) and archived header times. No network is required.
