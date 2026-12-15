# F22-04 has an observing date and a filename, but no matching printed panel

**The star and observing session match. The nominal radio track failed.** In the [Franz et al. journal article, Table A1](https://iopscience.iop.org/article/10.3847/1538-3881/ac46c9/pdf#page=8), TIC459942762 is listed at 06:56 on 21 December 2019 in X band. The first corresponding Green Bank scan starts at 06:56:18 UTC. Its coordinates agree to within 0.001° per axis. The journal shows four examples in Figure 5. Figure 4 is a histogram.

## How a fifth entry appeared

The [arXiv v1 source](https://arxiv.org/src/2201.00918v1) lists five candidate filenames in the LaTeX for that figure. Four are active and occur in the archive. Line 212 referring to TIC459942762 at 11,109.661172 MHz and +0.08 Hz/s begins with the LaTeX comment character. Its image file is absent. The [Ricardo Pinho scorecard source table](https://github.com/rpinho/breakthrough-listen-soi-rfi-battery-2026/blob/d3516ca513014578ca03a418d3cdd929ca8ec218/data/candidates_literature.csv) includes that fifth filename as F22-04. Treat it as a lead recorded in source material. It does not establish that this exact example was among the authors’ printed classifications. We have no information about why the panel was omitted.

[Source inventory and line numbers](inventory.json) · [Raw archive observations](../radio_recovery/README.md)

## What we measured in the six scans

The [initial test](PLAN.md) searched 71 possible starting channels within 100 Hz and 18 drift values. Even the best line selected using just the target scans scored only 0.21 on average, below the required 0.75. This leaves the event at the nominal frequency unresolved. The test does not exclude a faint, variable or differently referenced signal.

A **different line 4,783 Hz below** the filename frequency was the brightest feature across the 4,097-channel window. We noticed it after the first test. The separation exceeds the original ±2,000 Hz tolerance. We have no evidence connecting this feature to that filename. Fitting the brightest channels on the three target scans gives +0.078754 Hz/s. The largest prediction errors across all 16 integrations in each of the three intervening or subsequent comparison pointings are 1.96, 1.82 and 2.33 Hz, below a single 2.794 Hz channel. The telescope moved 1.36° to 1.80° away based on recorded coordinates. A nine-bin power centroid gives a maximum error of 1.56 Hz. These are exploratory fits after looking at all the maxima. A signal present across stars favors interference. Its source remains unknown.

**The surrounding band is crowded.** Of 2,048 overlapping nearby start windows, 828 passed the continuity thresholds. Independent bin extraction reproduced the scores. Passing windows share only 104 distinct winning start bins. This is why similar slopes and strong signals elsewhere cannot identify the original feature. These percentages are descriptive, with no trial-corrected significance.

## Replay and limits

Run `sh verify.sh` alongside the sibling radio_recovery package, or pass its path as the first argument. Python 3.12 and NumPy 2.5.5 were used. To reconstruct the inventory run `python3 extract.py SOURCE PDF` using the linked arXiv source and journal PDF with PyMuPDF. The script pins their SHA-256 digests. [Nominal scores](results.json), [exploratory fits](wide.csv) and [amended controls](WIDE.md) retain the failures. No classification was changed or communicated externally.

On simulated spectra the initial test recovered 2,048 of 2,048 planted tracks and none of the same number each of noise, target-only and scrambled examples. Simulations do not capture the real archive background. For the exploratory fit the initial broad control admitted 337 of 4,096 shuffled examples because nearly stationary lines move too little for within-scan permutations to break the fit. Restricting to the pre-existing slope range of magnitude 0.06 to 0.10 Hz/s recovered all 4,096 injections and passed zero shuffled or independent controls. That restriction preceded the numeric fit, after the line was seen. Nothing here measures the chance of a signal from extraterrestrial life.
