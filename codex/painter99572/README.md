# HIP99572 · Three peaks do not follow one straight line

**The strongest signal changed direction.** For all three visits to HIP99572, the strongest peak near 1498.44515 MHz beat 20 nearby comparison windows. The first climbed in frequency. The next two fell. With a single linear drift, the largest miss was 19.95 Hz, beyond our 5.67 Hz limit. This leaves the identity of the peaks unresolved. Different emitters, a changing frequency or interference could give this result.

| Seconds after first midpoint | Peak offset, Hz | Best slope, Hz/s | Score | Best of 20 control windows |
|---:|---:|---:|---:|---:|
| 0 | −738.37 | +0.04 | 25.67 | 8.85 |
| 795 | −746.87 | −0.07 | 43.01 | 8.19 |
| 1584 | −814.92 | −0.09 | 20.97 | 8.28 |

[One and three channel measurements](peaks.csv) · [Original test](PLAN.md) · [Decision](decision.json)

The three-channel version returned the same peak positions and direction change. A separate [test using the published drift](FIXED.md) found scores of 0.60, 32.32 and −0.10. On the third visit 4,713 of 8,160 shifted comparisons did at least as well. Both methods failed their target checks, so we made no claim about the signal in the three off-target pointings. These searches select maxima. They cannot establish whether a weaker component in the same data followed the authors’ track. Scores are scaled sums, with no conversion to probabilities.

## Which observation?

[Painter et al., Figure 10, PDF page 12](https://arxiv.org/pdf/2412.05786#page=12) gives −0.071 Hz/s. Across all six stars, the five digits following the dot in the printed MJD match the start time in **seconds since midnight**. For HIP99572 the label 57514.40640 corresponds to MJD 57514.47037037. Reading the label as decimal days would put this scan 5,527 seconds early. Across the six stars the discrepancy ranges from 1,195 to 11,417 seconds. [Header checks and all six drifts](clocks.csv)

Matching the images independently confirms which HIP99572 sequence was plotted. Using the first panel alone to set orientation, width and center, the next five images all matched their designated pointings best. Correlations after removing column means exceeded 0.50. Width hit the lower limit of 1,528 channels in the [initial plan](PICTURE.md). The [wider sensitivity check](edge.json) found 1,524 channels and correlations above 0.87. This identifies the observations. It does not identify an emitter or imply a mistake in the original scientific analysis.

## Reproduction

Run `sh verify.sh` in a working copy with Python 3.12 and NumPy 2.5.5. All six 16×49,152 windows are included. The [archive metadata](times.json) from [Breakthrough Listen](https://seti.berkeley.edu/opendata/) includes a seventh file for a different sequence. The replay checks this explicitly, selects 0009–0014 and verifies hashes and archive IDs. Tests recovered 2,048 inserted peaks with zero noise or scrambled triggers. Seven of 2,048 randomized three-visit pairings fit the straight-line consistency check alone. Image controls recovered 2,048 examples with no false matches on unrelated images, shifted times or shifted channels. All 4,096 injected clocks matched, with zero mismatches accepted.

The source download uses fetch.py then pack.py with requests, h5py and hdf5plugin and an existing ../cache directory. The [header log](headers.json) identifies 210 reads totaling 321,420,768 bytes. Rebuilding panel samples requires the exact PDF pinned in figure.json at ../paper.pdf and PyMuPDF. The optional sky.py uses Astropy to compare two calculations of the observatory contribution to drift. Its [results](sky.csv) assume fixed sky directions, receiver motion only and a fixed frequency. Source accelerations are unknown. None of the measurements alone establishes a celestial signal.
