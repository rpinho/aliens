# Does a frequency inversion survive the six earlier scans?

For a steady signal from a fixed direction **above the horizon at all nine measurements**, the best possible Earth-motion fit misses at least one frequency change by 36.57 Hz. A hypothetical frequency inversion around the nearby digital center reduces that miss to 3.15 Hz, about 1.11 channels. A one-channel tolerance rules both out. Two to four channels admit the inverted case. This is a counterexample to treating the sign as immaterial.

| On-star and earlier peaks used | Recorded sign | Inverted sign |
|---|---:|---:|
| 3 on-star | 35.02 Hz | 0.75 Hz |
| All 9 | 36.57 Hz | 3.15 Hz |
| All 9, horizon lowered 2° | 28.32 Hz | 3.15 Hz |
| All 9, no horizon check | 3.15 Hz | 3.15 Hz |

The [earlier bound](../radioref/README.md) only required visibility at the first on-star midpoint. Here every tested midpoint must qualify. The three on-star and six earlier peaks all enter the fit, so these comparisons have no independent validation sample. The projection treats nine selected peaks as one tone even though the telescope moved by tens of degrees. The [missing direct counterpart](../radiostability/README.md) weakens the specific reflection idea. We do not know of an inversion in this observation. These fits cannot establish any physical source, direction, or common emitter.

## Method

Run `python3 -B solve.py` with NumPy 2.5.5, Astropy 8.0.3 and the adjacent mlc8 archive. Compare to [the log](log.txt). Negative one denotes inversion, None relaxes visibility, and the final vector lists frequency errors relative to scan 33. The [plan](PLAN.md) was recorded after earlier measurements were known.

For each direction n we predict frequency change as F times the velocity change projected along n, divided by c plus the reference velocity projected along n. We reflect around 1725.5859375 MHz in the inverted trial. A common error tolerance on all changes becomes a set of linear inequalities on n since the denominator stays positive. We test existence on the unit sphere by checking the poles, extrema on each boundary circle and every pairwise boundary intersection. Bisection finds the least feasible tolerance. Three random coordinate rotations reproduce each optimum to 0.00001 Hz. Independent velocity projection tests recovered 4,096 random directions. No time permutation yielded a fitted direction length within one percent of unity. This verifies a numerical identity with noiseless data, without calibrating telescope behavior.
