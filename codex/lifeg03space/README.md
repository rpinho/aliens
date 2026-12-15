# Does the 1,119.45-day orbit survive the space observations?

**It fits in a Kepler data gap. TESS missed both later repeats. A simple velocity check cannot identify this period reliably.** The independent ground observations at the proposed times are the useful next test. No evidence for technology or life. This candidate was selected after inspecting ground-based results, and lies outside the five published preferred windows.

## Scorecard

The [MAST footprint lookup](https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=301.564386&dec=44.456886) returned eight sectors. Comparing the time stamps of all eight to the union of 21-hour windows, the last exposure before the September 2022 event is at least 596 hours early. The October 2025 event is over a year beyond the final sector. The reference 2019 event has 636 overlapping time stamps. The Kepler 2010 Q5–Q6 break admits periods 1119.38191–1119.51669 d after allowing ±0.004 d epoch error for every combination. At the extreme edges of the wider proposed interval two valid exposures can graze the possible event. They do not cover the nominal center. Increasing the duration to 24 h still leaves 1119.40274–1119.49586 d. See [window.txt](window.txt).

Using the 43 measurements from Table B1 of [Madurga-Favieres et al.](https://doi.org/10.1093/mnras/stag1273), 29 day bins and a fitted offset, the positive circular radial velocity amplitude is 139.54 m/s at fixed 212 m/s jitter. The chi-squared improvement of 5.6725 is equaled or exceeded by 71 of 8,192 shuffled series at this one period. Testing all 18 period centers raises that to **339 of 8,192**. Simulating independent Gaussian errors gives 236 of 8,192. These are exploratory tests. Dates were selected with knowledge of earlier evidence, and whitening or a time trend can alter the null.

Injecting a 162 m/s circular signal into the Gaussian simulations, 4,460 of 8,192 trials cross the global 1% threshold somewhere. Only 359 select this exact period center and cross the threshold. The data fail the power and significance requirements.

The duration consistency check fixes impact parameter and radius ratio, profiles stellar density and finds an eccentric example with 21.0001 h between exact contact roots, 404.4 kg/m³ and K = 239.9 m/s. The best eccentricity reaches the grid edge at 0.30. No eccentricity prior, transit shape likelihood, starspot model, or comparison of model evidences is included. No period ranking is justified by those optimized examples. See [orbits.txt](orbits.txt).

## Verification

Run sh replay.sh in the work/ir_late/env Python environment. With an optional path to work/lifeperiod/data the replay checks every original file digest and re-extracts timing. The compact file retains timestamps, exposure spans, quarter or sector and flux availability. The sign of the circular model, velocity offset invariance and exact circular injections are tested. Coverage checks include 4,096 planted and 4,096 displaced dates against two implementations. Inputs are NASA Kepler and TESS via MAST, and the published radial velocity data. No AAVSO data are included.
