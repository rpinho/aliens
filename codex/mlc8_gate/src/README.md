# MLc8 early control and forecast sensitivity

**Strong drifting radio power appears in directions 48.0° to 55.3° away from HIP62207 before the target scans.** The three strongest early peaks exceed 100 on the single-channel search statistic. Across scans 27–32 the six central-window maxima follow +0.13454 Hz/s with residuals under 0.53 channels. The independent early-only fit predicts the compact cutout's first peak to within 1.54 Hz, then misses the next two by 11.22 and 15.64 Hz. The nearby activity makes interference a concern. Neither continuity nor a common transmitter is established.

The plan used the compact scan peaks at −7, −46 and −84 channels to predict all early rows. This is a diagnostic, conditional on the eventual wider-window training gate. No score here represents a Gaussian significance.

* The exact predicted three-bin sum scored 68.78 on a median absolute deviation scale with zero of 3,010 displaced sums stronger. All 27 one-bin perturbations still clear the nominal score gate. Clipping input cells to ±3 gives 17.23. Removing scan 32, which contributed 80% of the total, leaves 14.37.
* The harder checks matter. Six nearby offsets, −1 through −6 channels, beat the center. The strongest is −3. Shuffling row order within each scan beats or ties the prediction in 293 of 4,096 trials. The large score mostly measures proximity to powerful drifting emission. The exact forecast lacks the same support.
* These neighboring-channel, deletion and scramble checks were added after seeing the high score. No extra detections are claimed.

## Why distant forecasts are fragile

Of 2,048 simulated exact linear tracks, rounding training peaks to integer channels displaced at least one predicted integration by two bins or more in 476 early sequences and 608 late sequences. This happened in none of the intervening OFF scans. Under every combination of single-bin shifts to the three compact peaks, all 27 combinations still passed the rate and residual criteria. Worst-row displacements reached five bins in both distant groups. The simulations model rounding alone and have no observational error.

Direct noise and row-scramble controls each produced zero of 2,048 above threshold. All 2,048 planted tracks were assigned the right channel. Synthetic peak fitting accepted 19 random middle-peak pairings and 111 time reversals, including near-zero slopes. Reversal therefore cannot serve as a reliable exclusion control in isolation.

## Primary-code review

The main code uses filenames checked against header timestamps, computes elapsed offsets at integration centers, and checks the predicted channel margins. One caveat affects failure handling. Without a passing gate, legal peak triples can project beyond the control bandwidth. In those cases the primary assertion may stop diagnostic export before the decision is written. The independent measurement function returns no score for invalid footprints. Accepted fits keep the linear and quadratic projections within 1,092 bins by conservative bounds from the maximum slope, two-channel residuals and polynomial interpolation weights. The valid margin exceeds 2,140 bins.

The wide training subwindows each use −512 through +511 anchors, with drift offsets extending into neighbors. Neighboring competitors can share pixels. Their rank is a screening rule. The reported score gate alone still requires the separately recorded training gate. Specific positive controls from the original procedure are weaker than a full simulation of the band's interference.

## Local replay

Supply NumPy and Python on PATH. Pass the primary mlc8 folder as the argument. The cache and compact interim inputs are separately pinned in SHA. A fresh clone of 61a1835 reproduced REPORT.txt byte for byte and stayed clean.

    sh verify.sh ../../mlc8 > /tmp/replay-mlc8.txt
    cmp REPORT.txt /tmp/replay-mlc8.txt

When the primary 18-scan results exist, run the following to compare the independent per-scan 13-block training gate and all three linear measurements.

    python3 -B test.py ../../mlc8 --full
