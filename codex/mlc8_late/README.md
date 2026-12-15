# Frozen late predictions

Neither straight-line prediction passed the six later scans. The fit to the earlier comparison stars scored 2.59 with 19 of 3,010 shifted tracks at least as strong. The target-only fit scored 1.02 with 462 shifts at least as strong. Both obtained three positive scans of six. The paired scan-swap test gave 21 of 64 alternatives at least as favorable to the early fit. Both predictions missed the predeclared criteria. These observations cannot show that the earlier signal stopped or that its source changed.

[Full results](RESULTS.txt) cover all 18 files. PRELIMINARY.txt records the earlier freeze. No late measurements were used in setting these tests. Existing secondary reports were known in aggregate.

Plan 76d544 fixed the two linear predictions, six gates and interpretation. The early fit is +0.1345367035 Hz/s. The compact target fit is +0.1438157600 Hz/s. Their three-channel windows are disjoint in every one of the 96 late integration rows. Both were independently verified against the available full-size earlier archive scans. Extrapolation errors grow rapidly outside the training span. Neither a failed forecast nor a stronger alternative can determine the source of the emission.

## Replay

Run `python3 -B replay.py` with Python 3.12 and NumPy using the adjacent mlc8 bundle. It regenerates a temporary local cache from all 18 arrays and checks every output line against RESULTS.txt. The original cache and clean clone gave identical logs. No network access is needed.

## Calibration limits

All 2,048 reduced-band injections passed the power, rank and positive-scan criteria. Each of time-disorganized tracks, zero-signal noise and wrong predictions produced one nominal detection in 2,048 independent noise draws. The wrong prediction uses the competing forecast, alternating the planted direction. Both full-size injected examples passed all criteria and beat the alternative. In separate permutation tests, each direction recovered 2,048 of 2,048 exact scan injections while 9 noise draws, 8 reshuffled-label draws and no stationary cases passed the scan-shuffle gate alone. Identity is included among the 720 scan permutations and 64 paired sign flips.

These controls establish software behavior for injected narrow tracks in synthetic white noise. Actual receiver interference can be correlated, and pointings alternate. Scan and time permutations are therefore stress tests. They have no guaranteed statistical interpretation as false-alarm probabilities. The drift grid rounds to integer channels, and the late scans alone provide only six independent scan labels. Scores use median absolute deviation normalization and cannot be read as Gaussian significance.

The ancillary check runs as python3 -B sensitivity.py. In 2,048 synthetic reduced-band tests per cell, power of one row-standard unit per integration produced 1,920 nominal first-stage hits on the exact linear path but only 133 when the true track bends by ten bins at the last scan. This synthetic counterexample illustrates fragility to nonlinearity. It supplies no evidence of an observed bend and never changes the fixed two forecasts. See SENSITIVITY.txt for all amplitudes.
