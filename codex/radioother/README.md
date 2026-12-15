# HIP 100064 forecast tested on 18 additional Green Bank scans

**The first six passed. The next six fell short, and the final six missed clearly.** All twelve of the first two groups showed above-median power on the predicted track while the telescope pointed 14.5° to 29.0° away. The direction change makes interference plausible. We cannot establish whether one signal persisted, identify an emitter or associate it with HIP 100064.

We projected the line through the last two [measured HIP 100064 peaks](../hip100064/expect.csv) forward with no adjustments, using the UTC times in the file headers. The published slope was tested separately. [The first plan](PLAN.md) required **both** groups to pass. We fixed the [third test](THIRD.md) after learning the first two outcomes and before opening the third set of spectra.

| Subsequent scan group | Score | Frequency shifts at least as strong, of 3,010 | Positive scans | Clock rank of 720 | Outcome |
|---|---:|---:|---:|---:|---|
| 9–14 | 4.149 | 7 | 6 | 1 | Pass |
| 15–20 | 3.815 | 15 | 6 | 17 | Miss |
| 21–26 | 1.032 | 451 | 4 | 297 | Miss |

The test sums three channels per 18-second integration and compares the pooled power to translated frequencies using a scaled median absolute deviation. Passing requires a score above four, no more than 15 translated scores as strong, four positive scans and a top-three rank among permutations of scan times. Scores have no Gaussian significance interpretation. The first 12 scans pooled scored 5.51 in a follow-up check. This cannot override the original replication failure.

## How the result changes

- On group one, the original test passed with one, three and five channels. Moving the forecast by one channel in one direction failed. Removing a local 101-channel baseline also dropped the score below four. The published +0.051 Hz/s line, a global line through all three anchors and a quadratic all missed in every group. An independent nearby-peak search found no central window that won against all 24 competitors in the initial twelve scans.
- The strongest alternative window contained an apparently stationary peak at 1412.5 MHz. We used this as a positive control in scans 21–26. The nearest bin was the local maximum in every scan, beating all 3,010 comparison bins each time. The control was 378,846 channels from the nearest assumed FFT edge and the candidate trajectory was at least 384,249 away. This does not calibrate the receiver or prove a common origin. The third group failed under sign reversal, row baseline subtraction and restricted sub-bands. A frequency-axis reversal with matching index reversal reproduced the original powers.
- In the 12-scan diagnostic, no scan-time permutation among 4,096 matched the measured sum. By contrast 1,054 within-scan circular shifts did. The slow drift leaves 70% of the same aperture cells under those shifts. The conditional comparisons share data and have no guaranteed false-alarm interpretation.
- In reduced-band white-noise checks, all 4,096 artificial signals passed the amplitude, rank and vote screen, with two noise and zero displaced passes. At all 3,010 control positions of each actual group, inserting two standardized power units per row passed that screen. At half a unit, only 296–363 passed per group. The clock test is separate. A weak transmitter could be missed.

## Source and verification

The [Breakthrough Listen archive](https://seti.berkeley.edu/opendata/) supplied 18 Green Bank HDF5 files, ordered by [catalogue time](catalog.json). We downloaded 630 byte ranges totaling 907,959,431 bytes. Independent LZ4 and bit-plane decoding verified all 4,718,592 archived frequency samples. [First twelve headers and hashes](headers.json) and [last six](headers3.json) identify exact byte ranges. The comparison uses these additional 2016 observations and the [prior study](../hip100064/README.md). These are new tests of archival data.

For a local replay use `sh replay.sh` with Python 3.13.17, NumPy 2.5.5, SciPy 1.18.1. Supply the cache directory as a single argument with Homebrew liblz4 for independent raw checks. [First results](result.txt) preserve the original tests. [Diagnostic output](diagnostic.txt) adds the qualifying comparison block. [Stress plan](CHALLENGE.md), [results](stress.txt) and [third group](third.txt) separate the follow-ups. The initial report formatting failed on a NumPy scalar and was corrected before the first scores printed. The replay checks the corrected output.

To reacquire, create a sibling `cache` directory and run `fetch.py` and `fetch3.py` with h5py, hdf5plugin, NumPy and requests installed. Then run `pack.py ../cache` and `pack3.py ../cache`. Reacquisition is optional and requires network access.
