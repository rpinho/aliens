# MLc8 frequency context

**Interference was already the published UCLA interpretation. The transmitter remains unknown.** See [the primary-source register](SOURCES.md). A 2025 Green Bank memo mentions narrow interference at a rounded 1725 MHz in a different observation. Our local measurements resolve that neighborhood. They cannot identify the memo's line, an operating mobile service or a spacecraft.

## Which frequency belongs to which instant?

* Ma et al. quote 1,724,972,561 Hz. Computing the center of their snippet from the HDF5 grid gives 1,724,972,561.401 Hz. Its 1,931 Hz difference from UCLA's frequency reflects different quantities.
* Margot et al. give 1,724,970,630 Hz **at scan start** and a drift of +0.138 Hz/s. The header and Ma Figure 17 agree on 2016-06-04 02:24:07 UTC. The 16 integrations span 287.779586 seconds. At their midpoint the UCLA prediction is 1,724,970,649.857 Hz, just 0.414 Hz below the measured peak center. Channels are 2.836 Hz apart. Using the same start frequency and Ma's negative signed rate would miss that peak by 38.40 Hz.
* The earlier six-scan fit independently predicts 1,724,970,629.377 Hz at the start of scan 33. This is compatible with the integer UCLA label. The initial UCLA linear rate extrapolated through gaps misses the next ON centers by 7.50 and 9.26 Hz. A short-run fit does not establish phase continuity or identify one transmitter.
* The Ma table MJD falls 135.56 seconds after header start. Taking the four printed decimals of UCLA's MJD literally gives seven seconds earlier. The precise header supersedes both. Changing start time by a second shifts the UCLA prediction by 0.049 channels. A nominal half-integration timing ambiguity shifts it by 1.24 Hz. Measured channel position alone would be insufficient to settle all epoch conventions.

## Direct local check

The normal 16,384-bin extraction ends 6,141 Hz short of 1725.000 MHz on the high side. Its parent HDF5 chunks each contain 1,048,576 channels. Scans 27–38 were re-read from existing local byte ranges, all verified against the recorded hashes. No later scans entered this experiment.

| Test | Result |
| --- | --- |
| Nominal 1725 MHz three-channel stationary sum | Early 0.006, ON 0.747, OFF 0.850 |
| Maximum scan statistic within about ±1.45 kHz of 1725 MHz at 61 slopes | 5.027 |
| Other comparison windows with an equal or higher maximum | 11 of 16 at 100 kHz steps and 11 of 18 at 10 kHz steps |
| Maximum around 1724.970 MHz, the planned positive control | 158.58 on scan 30 near +0.14 Hz/s |
| Largest maximum in any of the other 34 windows | 5.875 |

No stationary center passed the stated diagnostic in any group. The known moving feature was present within the positive control's search neighborhood. Its maximum falls 171 channels from that window's central bin. Neither the negative fixed-frequency test nor the positive drift search establishes the precision of a separately reported rounded label. Overlapping comparison data preclude an independent-trials interpretation. These window maxima are search statistics, without probability calibration. Narrowband interference can arise away from round carrier frequencies.

The central replay ran 2,048 trials per class on reduced spectra. It recovered 2,045 synthetic stationary signals, accepted two shuffled, one wrong-channel and one pure-noise case. The first broad survey was prompted by the memo. This is exploratory follow-up, separate from the late-scan protocol.

## Offline replay

With Python, NumPy and shasum, run the following from this folder.

    sh verify.sh

This verifies the included central extraction, epoch calculations and MEMO.txt. ROUNDS.txt records all 35 controls. The larger 176 MiB comparison array is deliberately separate. Pass its path as the only argument to verify.sh to replay all comparisons. To recreate it locally, use the original mlc8 directory with cache and deliver, Python, h5py and hdf5plugin.

    python3 -B extract.py ../../mlc8
    python3 -B round_extract.py ../../mlc8
    sh verify.sh round.npz

The scripts have no network calls. The original record contains 35 range checksums per scan. Each temporary reconstruction uses a sparse logical file of about 15 GB, and requires sparse filesystem support. Full-file archive digests cannot be checked from these ranges. Acquisition metadata in input/times.json records direct source URLs.
