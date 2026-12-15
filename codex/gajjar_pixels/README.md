# Which Green Bank spectra match the published images?

**Six of the seven recovered events match every displayed scan under a fixed alignment.** The seventh, G21-06, has a discrepancy in its final scan. This tests the provenance of data for seven Galactic Center cases in Ricardo Pinho’s scorecard. It makes no claim about the nature of the emitter.

We used [Gajjar et al. 2021, Figure 7 on PDF page 16](https://arxiv.org/pdf/2104.14148#page=16) and the [public archive spectra](../radio_recovery/README.md). For each panel we fitted the width, orientation and whole-channel offset to the first scan alone. Then we locked the geometry and compared the five others with their predicted archive data and each wrong segment. For A00 the paper pairs the field with C01 and omits two C07 observations in the same interval. The measured sequence agrees with this selection.

## Results

* The 30 held-out comparisons of panels b, c, d, e, f and h have row-rank correlations of at least 0.9316. Removing the temporal median at each frequency still gives at least 0.9140. The strongest wrong-scan rank correlation across the seven panels is 0.0674. The correct pairing wins in all 42 segments.
* Panel i shows 6,408.017107 MHz. Its first five comparisons give 0.790–0.803. The last gives 0.268 and fails the required 0.50. We kept that failure. A one-channel shift helps but still fails. Allowing the last plot an extra two columns and a one-channel shift gives 0.609 on its second half. The results had been seen before this adjustment. It is a possible rendering or extraction difference. Its cause is unresolved.
* [Alignment results](matches.csv) · [Offset test](residual.csv) · [Width test](width.csv) · [Initial design](PLAN.md) · [Follow-up](ADJUST.md).

## Checks and replay

From a working copy use `sh verify.sh` with the radio_recovery folder alongside this one, or pass its path as an argument. Python 3.12, NumPy 2.5.5 and SciPy suffice. The first six rows in each case CSV compare the six displayed segments with all six matching-configuration archive scans. The remaining six rows subtract per-frequency temporal medians. Each value pools within-row ranks across the segment, retaining the middle 80% of displayed ranks, reducing dependence on bright lines. Overlays outside the color scale are discarded. The offset and orientation tests recovered 2,048 planted cases, with no matches among 2,048 unrelated and 2,048 frequency-scrambled cases each. These tests do not validate all image rendering choices or provide a probability of an astronomical source.

panels.npz contains sampled color indices from the seven panels, derived by mapping the embedded PNG color values to the nearest viridis level. Use `python3 extract.py PDF` with PyMuPDF and Matplotlib to rebuild from the linked arXiv PDF. SHA-256 is checked by the script. The wide plot has more channels than displayed columns and the direct sampling is approximate. The other six use channel-center sampling. With no original plotting environment we cannot assume identical trimming, resampling, rounding or normalization.
