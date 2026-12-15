# P24-02 audit plan before extracting new raw rows

The released P24-02 and P24-03 entries are matched to the two HIP targets from Painter et al. The published common frequency 1412.48393 MHz is known. The prior secondary detector's on-track estimates are also known, roughly +540 Hz and +90 Hz at the first midpoints, respectively. The P24-02 cadence is primary. P24-03 is a positive comparison for a reported distant recurrence. Check for date ambiguity. Do not infer identical transmissions merely from a shared broad frequency.

* Use uniformly spaced raw rows 0,3,6,9,12,15 in each of 12 public scans (72 rows). This limits archive traffic and trades sensitivity for full time coverage. Preserve ±8,000 channels for replay.
* Measure robust row-normalized excess near each pre-existing midpoint and slope in ON visits and test OFF pointings against smooth ON interpolation/extrapolation. Compare against wrong-frequency offsets within the same scan. Report both fixed and searched results, even for failures. Check for a line exactly at the comparison frequency.
* Independently summarize apparent frequencies and slopes on the sampled rows and contrast between-target continuity with within-target behavior. Consider Doppler shifts only under explicit source assumptions. Draw no extraterrestrial inference from non-detection or regional coincidence.
