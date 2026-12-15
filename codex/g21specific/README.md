# A second radio line crosses the test window

**The final G21-07 comparison scan cannot separate the two lines.** The nominal frequency and drift stand out in the first target scan. A different bright feature runs through both fields about 28 Hz higher at the start. Over six scans, the five-channel window around the nominal line moves onto that feature.

![Actual observations and the published frequency track in cyan](beam.png)

The original five-channel score crossed 0.45 in two comparison scans. In the first it scored 0.484. In the last it scored 1.747, but **77 of its 80 samples** fall within two channels of the nearby fitted track. Only three remain outside that window, far too few to assess continuity. The corresponding count in the first comparison scan is zero. The neighbouring track was selected after looking at the data. Masking measures overlap and cannot tell which line produced a sample. [All six scans](overlap.csv)

## How unusual is the nominal frequency?

An independent calculation uses each channel’s rank within a row of 4,097 frequencies. It averages over a scan, then uses the median across pointings in each field. We kept the reported drift and starting frequency fixed and compared translated tracks 5 to 1,500 channels away on each side. No item among the seven passed the stricter requirement to rank in the top 1% in both fields for both three and five channels.

For G21-07, with five channels, **1.40%** of translated tracks in C11 and **2.34%** in C09 scored at least as high. Eight of the 40 closest shifts in each field also scored at least as high. A wide search finds radio power in both pointings, consistent with interference. These checks cannot reliably follow the specific published line across all six scans. They give no evidence for a technological signal from the Galactic Center.

This is a post hoc challenge of the [original fit](../g21blind/README.md). The publication images and raw data concern the same measurements. Positive controls recovered 2,048 of 2,048 signals. There were zero passes on noise and scrambled examples. Four of 2,048 nominal-only injections passed by chance. The synthetic controls use a shorter, narrower search and cleaner backgrounds than the observations. Adjacent channels are correlated. The observed ranks cannot be read as probabilities of origin.

[Fixed design](PLAN.md) · [Results](fixed.csv) · [Signal provenance and sources](../radio_recovery/README.md). Source data from Breakthrough Listen, Green Bank Telescope. Reported parameters from Ricardo Pinho’s candidate table based on [Gajjar et al.](https://arxiv.org/pdf/2104.14148#page=16). The chart uses natural log power centered on the median of each row, divided by 1.4826 times the median absolute deviation, with display limits of −1.5 and 6. Each strip runs downwards in time. The horizontal axis increases in frequency. Cyan marks the continuous window, rounded to discrete channels for measurement.

Run `sh replay.sh` with Python 3.12, SciPy and NumPy in a copy beside radio_recovery. Run `python3 plot.py` with Matplotlib to regenerate the chart.
