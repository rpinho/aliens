# Two Green Bank pointings share a frequency label, but their peaks differ

**HIP 100064 shows a strong line in the on-target measurements. The fixed test found no convincing continuation in the three off-target scans.** HIP 54677, a comparison observation highlighted in the original paper, showed a tempting off-target excess. The extra rows held back for this analysis failed the replication criterion.

[Painter et al.](https://doi.org/10.3847/1538-3881/adbc5e) described both candidates at 1412.48393 MHz and favored interference. The [released audit](https://doi.org/10.5281/zenodo.25146704) left both entries unexplained by its frozen rule. P24-02 had a partial recovery and P24-03 was not recovered by the primary detector. This independent reading of the same observations leaves those labels intact.

![Raw peak positions and the split off-target check](tracks.png)

## What the data actually show

The [Breakthrough Listen archive](https://seti.berkeley.edu/opendata) observations are 12.284 days and 129.85° apart. Each sequence alternates three scans on one star with three scans in other directions. We re-read rows 0, 3, 6, 9, 12 and 15 from every original high-resolution scan. For each on-target row we compared the highest bin near the earlier track with the brightest bin across approximately 2.90 kHz around the publication label.

| Case | UTC date | First, middle and last scan mean offsets above label | Rows agreeing with wide-window maximum |
|---|---|---|---|
| P24-02, HIP 100064 | May 21, 2016 | +537.7, +561.8, +584.0 Hz | 18/18 |
| P24-03, HIP 54677 | May 9, 2016 | +91.6, +200.7, +306.6 Hz | 16/18 |

The two rows that disagree with the wider search are marked hollow in the chart. An additional search over all 1,024 channels of the corresponding grid block and 61 slopes, without centering on the earlier peak, found the strongest on-target track within one channel of each of the six earlier estimates. In every on-target scan that score exceeded those in all ten adjacent comparison blocks. A stationary three-bin test at the literal label gave scores between −0.95 and +0.61 across the six on-target scans.

**One shared printed frequency does not establish one shared transmitter.** The authors searched overlapping 1,024-channel blocks. Their [PICKLES implementation](https://github.com/UCBerkeleySETI/pickles/blob/e4539e3066e0486409a3dd4d2acb1b835ff7d006/pickles.py#L443-L512) assigns frequency using a block index. With this archive's 2.835503 Hz spacing, the 512-channel grid falls at 1,412,483,933.66 Hz here, only 3.66 Hz from the printed value, within rounding to 10 Hz. This is also the midpoint index of the conventional block spanning both tracks. The code can label a half-overlapping block by its edge. The exact block selection and labeling used for the paper have not been recovered. The association is at the star, epoch and frequency-neighborhood level.

## Where the signal weakens

We predicted each off-target frequency from the closest two on-target scan centers. The first two predictions interpolate and the last extrapolates. The score sums robustly normalized power in the nearest three channels along that trajectory. A score is a diagnostic, not a Gaussian significance. We tested 1,120 identically shifted tracks at other frequencies in the same data.

| Test | Rows | Score | Shifted scores at least as high |
|---|---:|---:|---:|
| HIP 100064, initial off-target | 18 | 2.29 | 29/1120 |
| HIP 54677, initial off-target | 18 | 3.81 | 1/1120 |
| HIP 54677, withheld off-target | 30 | 2.06 | 52/1120 |
| HIP 54677, combined off-target | 48 | 3.96 | 0/1120 |

The HIP 100064 comparison is sensitive to width. One, five and nine channels give 0.12, 1.17 and −0.01. We did not retrieve its remaining off-target rows. HIP 54677 looked stronger, so we specified a gate before retrieving its remaining ten rows per off-target scan. It required a joint score above 3, no more than 11 equal-or-higher controls and at least two positive scan contributions. Only the last condition passed. The final comparison scan alone dropped from 3.75 to 0.30. The attractive pooled result includes the data used to choose this test. These are withheld integrations within a reanalysis. Previous studies already used the same observations.

## A narrow physical exclusion

Assume a single fixed sky direction, a constant barycentric carrier and only first-order geometric motion of the observatory. A source fixed in each named direction would have changed by −220.38 Hz and −213.39 Hz respectively from first to last on-target scan. We measured +46.31 Hz and +215.03 Hz.

Even allowing **any one fixed direction** for the combined data, the four first and last scan means cannot be matched more closely than a worst error of at least 52.76 Hz under this model. An unconstrained fit would need a direction vector of length 4.25. A physical direction has unit length. This is a deterministic consistency bound, conditional on associating the recovered peaks and trusting the frequency and time metadata. It does not locate the source, resolve the interference question, or rule out unrelated signals, acceleration or changing transmitter frequencies.

**Decision.** Do not promote either event as evidence of an artificial source in space. The available tracks disfavor a common steady sky tone. Local interference remains plausible. Establishing off-target continuity calls for another independent sequence with adequate signal and the track and significance criteria locked in advance.
