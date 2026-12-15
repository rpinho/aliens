# HIP 1444 image alignment check

The [paper's Figure 21, p. 26](https://arxiv.org/pdf/2412.05786#page=26) labels this window 1412.48555 MHz. The nearest 512-bin grid center in the archive is 1412.485385437 MHz. The nearest raw channel to the label is 58 channels higher in frequency. That difference is large enough to move almost every feature to a different part of the plotted window.

**Only the literal label position matched all six observations.** With linear interpolation the correct-scan correlations ranged from 0.576 to 0.605. With fractional pixel overlap they ranged from 0.802 to 0.817. Every strongest match picked the correct scan. The 512-bin grid point and both deliberately displaced centers failed, whichever renderer we used. The plot origin is consistent with the archived scan identity, even when the original grid assumption fails.

We tested both positions with the width, orientation and time order from the earlier comparison. Each display pixel was predicted by linear interpolation or a second algorithm averaging raw power by fractional overlap. Each method recovered all 2,048 simulated images with no wrong matches among 2,048 each of unrelated scans, permuted times and permuted frequencies. Two deliberately displaced centers provide real-data comparisons. The six scans share the same pipeline and analysis assumptions. A mismatch can arise from unmodeled choices of center, scaling or rendering.

Run `sh verify.sh` with Python 3.12, NumPy and [hip1444](../hip1444/README.md) in the adjacent folder. [Test design](PLAN.md) · [Correlation matrices](registration.json)
