# A forecast that misses a nearby drifting line

**Neither group of six new scans passed the advance test.** The three-channel forecast scored 1.19 and 0.37 against a threshold of 4. In the two groups, 355 and 1,058 of 3,010 shifted tracks scored at least as high. Strong injected lines passed all 8,192 recovery checks. The thresholds are descriptive and the scores are in scaled median absolute deviations.

A [previous test](../radiopower/README.md) found peaks 5, 10, 14 and 18 channels away from the initial nine-peak line. We fixed a slope correction from those offsets before downloading scans 45–56. This revised line predicts a drift of 0.10644 Hz/s. We used start times from the actual headers as in the earlier study. Catalogue times differ by a second on six scans. Using those times changes five rounded channels and neither verdict. The two comparison aperture widths, rounding once and holding the correction fixed within each scan also fail the specified screen.

## What the new data revealed

After the failure, we searched the 257 channel offsets centered on each prediction. The strongest three-channel window was 2, 3, 4, 6, 6, 7, 6, 7, 6, 5, 5 and 5 channels lower in frequency across the twelve scans. A broader five-channel window with the correction held constant within each scan passed on the second group only. Its score falls from 6.94 to −0.03 without scan 55. This is an exploratory choice. Neither the proximity nor the smooth change identifies a source.

## Replay

Run `sh replay.sh` next to mlc8 with Python and NumPy. [Plan](PLAN.md) · [catalogue forecasts](scheduled.txt) · [fixed test](first.txt) · [follow-up](follow.txt) · [archive URLs](times.json). We recovered 420 HDF5 ranges totaling 613,860,712 bytes. [Headers](headers.json) record hashes and times. Rebuilding the archive from the URLs needs h5py, hdf5plugin, requests, an adjacent cache directory, fetch.py and then pack.py. Measurements are a 16,384-channel band of each scan.

The fixed-screen controls translated the predicted track without re-estimating reference spectra. Adding two normalized units per center channel in every row gave full recovery. No unmodified translation or disjoint eight-row rotation passed. One scan-by-scan scramble passed. Translations overlap, and control rates are not probabilities for an extraterrestrial interpretation.
