# A variable screen can survive the paired infrared data if brightness also varies

**One explicit history reproduces all 106 infrared fluxes within a factor of 1.25.** It uses the same smooth continuum shape and extinction law at 53 instants, with independent amplitude and reddening at every instant. This construction has two adjustable quantities per two fluxes. It proves possibility under the stated tolerance. It does not show that such an absorber or luminosity history exists.

**The external optical comparison failed calibration. The predicted optical changes below are unverified.** No new ZTF target measurements were extracted. The earlier failed stellar-atmosphere gate remains closed.

## An optical prediction with a sharp caveat

The post hoc search selected two observations of Gaia DR3 5628404318169472, 26.09 hours apart, using the largest adjacent separation in the predicted optical ranges.

| MJD | SPHEREx pair in μm | Recorded mJy | Example predicted mJy | Example PS1 g | Example PS1 r |
|---|---|---|---|---:|---:|
| 61069.66197 | 2.172 and 4.835 | 28.48 and 19.56 | 34.76 and 17.86 | 22.04 | 18.71 |
| 61070.74920 | 0.756 and 2.457 | 20.15 and 24.35 | 16.72 and 29.46 | 15.29 | 14.05 |

The example is deliberately specific so that every point can be checked by substitution in history.csv. It uses a 1.472 ratio of maximum to minimum normalization and E(B−V) parameters spanning 0.030–3.000. Other histories differ. Under a common shape and R_V, allowing all admissible scales and screens at both instants, every feasible grid choice requires a brightening of **at least 0.809 mag in g and 0.629 mag in r**. The bounds are marginal by filter. They use all 53 windows to determine the feasible common shapes. At tolerance 1.20 the bounds grow to 1.654 and 1.300 mag. At 1.30 both bounds vanish. The wavelengths approach detector edges. This is a conditional prediction, sensitive to modeling, calibration and a post hoc selection, without a discovery probability. Of 31 comparison stars measured at both exact times, 29 admitted a history and none required a brightening. See prediction_bounds.csv and control_bounds.csv.

## Construction and limitations

For each simultaneous infrared pair, write the two log fluxes after removing the chosen Planck spectrum as y = s − kE. Here s is log amplitude and k is extinction optical depth per unit E. A multiplicative flux tolerance becomes a band around each linear equation. At each instant eliminate E in the interval [0,3], leaving an interval of possible s. Retain only shapes with nonempty intervals at all dates. Select one with a minimum span of s and verify both fluxes at every date. Use the finite 87-shape grid and five [Gordon et al. 2023](https://doi.org/10.3847/1538-4357/accb59) extinction laws. No stellar temperature is inferred. The table of optical bounds uses the fact that both optical response curves have higher opacity than either infrared channel for the five laws. This condition is checked in code, so band extrema occur at the feasible extinction endpoints.

With the 1.25 tolerance, 255 common shape/law choices admitted trajectories when E could reach 3. Restricting E to 0.70 left 12. Restricting E to 0.35 left none in this model. These figures concern every individual pair, stricter than matching detector-group medians. E is continuous. The optical g and r predictions are PS1 AB synthetic magnitudes at the infrared instant. No interpolation of the physical history between instants is justified.

The algebra recovered all 3,000 generated variable histories and all 10,000 sign-perturbed histories. It admitted zero of 3,000 scrambled arrays deliberately containing an impossible pair. Independent linear programming checked 60 synthetic cases and the chosen trajectory. These establish feasibility bookkeeping. They do not assign astrophysical probabilities.

## Failed tests retained

- A fixed-brightness classification flagged 32/99 comparison stars. That high rate precludes excluding extinction-only histories from this test. A single bad exposure can defeat the requirement to reproduce every measurement.
- Public ZTF single-exposure PSF catalogs give candidate g,r timings on MJD 61061, 61072, 61254 and 61255, within 2.5 hours of a paired infrared observation. These measurements are near each other in time, unlike exactly simultaneous images. A rapid change in opacity, flux or source mixture between them could affect the colors.
- On 63 comparison stars the smooth four-band test flagged 1 and the empirical alternative flagged 0. However, after template injection the respective recovery rates were 64.24% and 88.17% over 10,000 resamples, both below the frozen 90% requirement. Consequently neither evaluates the target. Repeated draws use the same finite stars. Scramble and random-pair checks are conservative residual bounds at a generating template. They are not additional independent stars.
- This analysis does not resolve the emitting components. An unresolved variable neighbor, non-Planck atmosphere, chromatic variability, nonstandard extinction, instrumental systematics or a separate continuum can all affect the result. Large changes in a fitted E parameter are not direct measurements of a foreground dust column.

## Reproduce privately

Run `PY=/absolute/path/to/python ./replay.sh` in this folder with Python 3.13.17 and requirements.txt. Read PLAN.md and HISTORY_PLAN.md for the two decisions. Local commits 0f0867c and 9541136 freeze the optical test, 35ad7a3 preserves its failures, 0f0867c together with HISTORY_PLAN.md specifies the constructive test, 8b4eeec seals validation, and 703ae49 specifies the witness. The optical change bounds are a subsequent sensitivity analysis. SOURCES.md covers acquisition, attribution and timing.
