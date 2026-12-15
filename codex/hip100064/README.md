# P24-02 · A held-out test of the HIP100064 observations

**Thirty additional measurements made with Green Bank pointing away from HIP 100064 passed the fixed comparison.** The joint score was 3.46. Only one of 1,120 shifted tracks scored as high. All three pointings contributed positively. The same test on the original 18 rows had failed. Weak power in other directions raises the possibility of interference, but the source remains unresolved. The score depends on the aperture width and the same line has yet to be identified across all six observations. The test used the original topocentric frequencies.

## Two ways to predict the signal

The published slope fails as a single extrapolation between visits. Starting at the first measured midpoint, **+0.051 Hz/s predicts a frequency 17.12 Hz too high after 836 s, then 38.22 Hz too high after 1,639 s**. A two-channel tolerance is 5.67 Hz. No comparison-pointing predictions based solely on that drift qualify. The paper may report a local slope. We tested the stronger assumption of a constant value across all three visits.

[Painter et al., Figure 10, page 12](https://arxiv.org/pdf/2412.05786#page=12) prints 57529.33332 beside the drift. The [header comparison](../painter99572/clocks.csv) shows the relevant start is day 57529 plus 33,332 seconds, equivalent to MJD 57529.385787. We used the start times from the Green Bank archives. The same filenames identify all six visits.

## A second prediction from measured peaks

The [earlier Green Bank comparison](../greenbank/REPORT.md) found a pooled score of 2.29 with 29 of 1,120 control positions at least as strong across 18 comparison integrations. That analysis used only rows 0, 3, 6, 9, 12 and 15. We reserved the other ten rows of each comparison pointing for an additional test using the same rule previously applied to HIP54677. The 30 additional measurements come from an existing observation. Previous research could have used them.

For each comparison we predict the track from the two closest target measurements. We interpolate twice and extrapolate once. Our [plan](PLAN.md) uses a three-channel aperture, a joint score over 3, at most 11 wrong-frequency scores at least as high and positive scores in at least two visits. Other apertures and the pooled sample are descriptive only. [Scores](recheck.csv) · [Timing and predicted errors](expect.csv)

## What weakens the comparison

Only the planned three-channel width passed. One, five and nine channels scored 2.44, 2.31 and 1.01. Pooling the earlier and later data gives 4.13 in three channels. Dropping any one of the 30 new integrations leaves a score above 3. Dropping an entire visit gives 3.32, 2.65 or 2.50. In 4,096 independent circular shifts of the row order within the comparison scans, 55 scored at least as high as the real sequence. Reversing the time order gave 0.20. Nearby shifted trials share channels, so a time shift can retain real power. Tests on 2,048 strong planted tracks confirmed that a one-row shift retained every detection in that example.

On a denser grid 31 of 11,182 frequency shifts between 710 and 6,300 bins matched or beat this score. Within 17 to 700 bins none of 1,368 did, with the closest at 3.44. These are dependent controls from the same data. They do not give a false-alarm probability. The checks followed the result. [Stress tests](challenge.json)

## Which frequency is in the picture?

The [article text on page 11](https://arxiv.org/pdf/2412.05786#page=11) reports 1412.48393 MHz for HIP 100064 and HIP 54677. Figure 10 labels the plotting origin for HIP 100064 as **1412.48539 MHz**. The authors may be reporting different quantities. The [initial comparison](PANELS.md) used the text value with the fixed orientation and scale from HIP 99572. It failed all six image comparisons. We then read the figure axes and repeated the comparison, changing only the frequency origin. The two centers are 512 channels apart after rounding to the archive grid. All six images then matched the correct scan with correlations between 0.509 and 0.530. There is no change to the frequencies used in the comparison-pointing analysis. This secondary check identifies which data were plotted. It cannot identify their emitter.

[Secondary plan](REFERENCE.md) · [Both registration matrices](secondary.json) · [Original fixed result](image.json)

## Replay

Run `sh verify.sh` in a working copy under Python 3.12 with NumPy 2.5.5 and SciPy 1.18.1. The controls injected 2,048 signals and recovered all of them, with one noise-only trigger, zero shifted detections and zero single-visit detections. A second set of 2,048 synthetic tracks checked channel shifts, sign, power sums and rejection of displaced windows. The real shifted scores share channels and integrations. They give a local comparison only.

For a fresh download make an empty ../cache and run fetch.py with requests, NumPy, h5py and hdf5plugin, then collect.py with the earlier greenbank directory as its first argument. [Archive entries](archive.json) come from [Breakthrough Listen](https://seti.berkeley.edu/opendata/). [Range hashes](reads.json) identify the HDF5 slices. The optional pdf.py requires PyMuPDF and the exact paper PDF in the research folder used for the preceding HIP99572 comparison. original.py preserves the earlier diagnostics.py calculation for comparison. The prior release is unchanged.
