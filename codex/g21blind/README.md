# The comparison beam matters at 4,199.527 MHz

**Of seven Galactic Center candidates, G21-07 gives the clearest evidence of a signal shared across pointings.** The signal remains in the C09 comparison field after fitting only C11 scans. All three C09 scans pass the original continuity threshold. Two also pass when we use the exact tabulated drift and frequency without optimizing. This supports the interference interpretation of [Gajjar et al.](https://arxiv.org/pdf/2104.14148#page=16). It cannot identify the transmitter.

## What the other six tell us

The first test finds two lines in all three comparison scans. The G21-05 fit is about 64 Hz away from the tabulated starting frequency. With the published drift and frequency, **none** of its comparison scans pass. The best fit on the first two nominal scans also fails on the third. A neighboring signal can fool the wider search. We leave this candidate unresolved by the present test.

For G21-07 the fit starts about 28 Hz away. Fitting just the first two C11 scans still predicts the remaining C11 and all three C09 scans. The wider fit has a different drift sign than the tabulated value. This leaves the identity of the fitted line uncertain. Pointing changes can retain signals from other sky directions or sidelobes. The five remaining cases fail the initial rule. Failure gives no evidence for an astronomical origin.

| Candidate | Fitted nominal mean | Comparison mean | Comparison scans above 0.45 | At the listed frequency and drift |
|---|---:|---:|---:|---:|
| G21-05 | 1.661 | 1.598 | 3/3 | 0/3 |
| G21-07 | 3.122 | 2.782 | 3/3 | 2/3 |

Means are normalized log power averaged over five channels, with extremes clipped. Both fits beat 2,502 shifted comparison tracks apiece in their own spectra. Neighboring channels and tracks are correlated. The count cannot serve as a discovery probability. The nominal and comparison directions trade roles across candidates. We kept the full eight scans for A00, including both C07 scans omitted from the figure.

[Original criteria](PLAN.md) · [Primary and reversed drift](scores.csv) · [Follow-up design](STRESS.md) · [Tight, listed and two-scan checks](stress.csv)

## Validation and replay

Before reading any real power, all 2,048 synthetic tracks passed. Zero of 2,048 noise, 2,048 scrambled and 2,048 nominal-only trials passed. Simulations use cleaner narrow lines and less crowded backgrounds than the real data. They validate indexing and recovery in that regime. A direct summation checks the selected track. Input powers and header bytes are checked against the saved digests. All original verdicts remain unchanged.

Run `sh replay.sh` with Python 3.12 and NumPy, keeping the [recovered windows](../radio_recovery/README.md) in the sibling radio_recovery directory. Alternatively pass the windows.npz path as the first argument. Power data from [Breakthrough Listen](https://seti.berkeley.edu/opendata), with literature parameters from [Ricardo Pinho’s scorecard](https://github.com/rpinho/breakthrough-listen-soi-rfi-battery-2026), CC BY 4.0.
