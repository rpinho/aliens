# A nearby drifting line appeared 48–55° away from HIP 62207

We searched six earlier Green Bank scans of four other stars. **The strongest drifting line predicted the published MLc8 frequency to within 1.77 Hz at the start of the first HIP62207 scan.** A single frequency channel is 2.84 Hz wide. Applied without refitting to that first target scan, the predicted path landed within two channels of the strongest raw peak in 12 of 16 integrations. All 16 had above-median power there.

The line was present at these frequencies up to 38 minutes before the target scan, consistent with interference. The test cannot establish a transmitter, demonstrate continuous emission through gaps or exclude a second overlapping signal. The earlier scans alternate HIP47513 with HIP46367, HIP46447 and HIP46454. The angular separations use pointing coordinates in the headers. We knew the published frequency and approximate drift range in advance. This is a targeted test of recurrence.

## What survived

The [frozen search](PLAN.md) covered 12,289 frequency bins by 121 drift rates from +0.070 through +0.190 Hz/s. Each row contributed a three-channel sum standardized by its own median and scaled median absolute deviation, clipped to ±4. The peak at +0.134 Hz/s scored 35.48 on the pooled scale. The best separated alternative scored 10.84. At the fitted line all 96 early rows had above-median power, with 72 hitting the clip. Three of the six scans saturated the score. Treat the velocity as approximate. Widths of one and five channels moved the predicted frequency offset from −1.77 Hz to −3.02 and −4.60 Hz. A median over scan scores gave −6.78 Hz.

- All six whole-scan holdouts scored positively, as did the complementary alternating-scan tests at 20.60 and 27.71. The restricted search within ±32 bins of the nominal crossing ranked first against 120 control windows. 
- In the [additional raw peak test](ADDENDUM.md), 67 of 96 early rows had their highest peak across the searched band within two bins of the prediction. Counts by scan were 0, 16, 11, 16, 8, 16. A Theil–Sen fit to **all 96** raw maxima gave +0.13794 Hz/s and a predicted offset of +2.93 Hz.
- No time permutation matched the fixed three-channel score among 4,096 global or 4,096 within-scan shuffles. The controls recovered 2,048 synthetic tracks in local grids with zero wrong-alignment detections. These diagnostics do not calibrate a full-search false-alarm probability. Scores are clipped sums divided by square root of row count. Repeated measurements can share interference.

## Reproduce

Run `sh replay.sh` with Python 3.12, NumPy and SciPy. Inputs are [Green Bank files](urls.txt) from the [Breakthrough Listen archive](https://breakthroughinitiatives.org/opendatasearch), suffix 0000, MJD 57543. The cache supplies 16 integrations per file and 16,384 descending frequency channels starting at zero-based channel 70,984,105. Input hashes are checked against header records. Scan 33 is kept separate from the fit. The nominal reference is 1,724,970,630 Hz at 8,647 s that day, an assumed crossing epoch based on the scan name. See [all scores](results.json) and [independent checks](audit.json). A first source manifest also listed unused 0002 files. The replay now enforces the exact seven filenames.
