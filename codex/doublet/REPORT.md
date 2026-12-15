# Could the 7847 Å line be blended oxygen?

**A single line fits best. A particular oxygen doublet fits nearly as well.** The line shape alone cannot decide between them. Additional weak lines favor Hα at a redshift of about 0.195. The imaging estimate raises a real alternative, [O II] at a redshift near 1.105. The target is close to a bright star and neither assignment is secure.

The [O II] interpretation predicts two lines 5.86 Å apart. The ratio of the redder to bluer component can range from [about 0.35 to 1.5](https://www.astronomy.ohio-state.edu/nahar.1/papers/mnrasl-o2lineratio.pdf) in the standard density limits. I asked how much adding that second line worsens the fit to the three DESI exposures of target 39628465707682391, letting the width and position adjust. Positive differences favor the single line.

| Red to blue flux ratio | Increase in weighted residual sum, Δχ² |
| ---: | ---: |
| 0.35 | 1.06 |
| 0.50 | 4.52 |
| 0.70 | 11.43 |
| 1.00 | 24.97 |
| 1.50 | 14.97 |

The best doublet sits at the high-density boundary, with the main peak at 7847.46 Å. At the opposite extreme the redder line takes over the peak. This explains why the penalty falls again at 1.5. The single-line center is 7847.45 Å. Four continuum and template variants give increases of 0.53–2.26 for the best allowed doublet. These are comparisons of fitted residuals, without a trials correction or a conversion to confidence.

## What the two interpretations predict elsewhere

With the redshift and velocity dispersion set from the main peak alone, a single-line Hα assignment puts [O III] at 5986.93 Å, Hβ at 5812.93 Å and Hγ at 5190.12 Å. The combined spectrum has positive fitted amplitudes of 4.35, 2.38 and 2.52 times their formal errors. The weaker [O III] member gives only 0.63. For the 0.35 oxygen doublet, [Ne III], Hγ and Hδ all give less than one formal error at their predicted wavelengths. Their intensities are uncertain, so weak features alone cannot exclude that model.

This is a follow-up on [the same data](../desi/REPORT.md). The hydrogen hypothesis was already selected after inspecting these observations. All three visits use the same physical fiber. Nearby β Coronae Borealis can contribute scattered stellar light. A spectrum on another instrument, spatially resolving the extended target and covering both the 5987 Å feature and the 7847 Å profile, would be much more informative.

## Checks and replay

* [Plan](PLAN.md) and [fit results](doublet.csv). Each visit has its own amplitude and local continuum. I used the native DESI response matrices, zero mask and positive inverse variance, a common Gaussian velocity width and a linear continuum within 18 Å. The alternative fits change that window, add curvature or remove the stellar model. The combined spectrum is a check only. Its measurements are not counted alongside the individual exposures.
* [Ratio scan](ratios.csv) allows the peak to move continuously between the two assignments. Ratios below 0.35 are numerical controls. All four central samples around each possible peak are usable in all three visits. Noiseless injection tests recover the singlet and the low, equal and high ratio pairs.
* [Other transitions](secondary.csv) include per-visit masks and both stellar-model choices. Line centers are vacuum wavelengths, with dispersion scaled to each line. The main numbers use the combined spectrum without template subtraction.
* Run `python3 compare.py`, `python3 ratios.py` and `python3 secondary.py` with NumPy and SciPy and the adjacent desi folder. These use the [DESI DR1](https://data.desi.lbl.gov/doc/releases/dr1/) exposures packaged in this archive. Credit to the DESI Collaboration.
