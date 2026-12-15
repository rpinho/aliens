# The June 2023 archive cannot decide the period

**The apparent June 2 dimming changes sign in blue once the comparison stars are matched for brightness. The observations neither establish a repeat nor exclude an interval of periods.** This is a private sensitivity audit. An astrophysical transit, if ever confirmed, would not establish an artificial origin.

## Which part of the prediction was observed?

* Selected and measured all 242 frames (3,424,000,320 bytes), including 20 each on June 1 in Maui and June 2 in Tenerife. Barycentric timing places 36 event frames somewhere in a 21 h transit for at least one trial period. One of those Maui frames exceeds the 90% peak cutoff, leaving 35 potentially overlapping frames. Only 2 matched Maui control dates exist. Its maximum modeled mean depth is just 0.061% across the two filters, so it supplies geometry only.
* Tenerife has 15 paired control dates and all 20 event exposures pass. The 46 min observation from 00:23:36 to 01:09:59 UTC covered blue first, then i′. For an exact 2458730.164 BJD TDB epoch, P=1367.8 d predicts a mean 0.0326% blue dip and 0.1226% i′ dip, both small compared to calibration uncertainty. The theoretical single-night photon counting floors alone are 0.062% and 0.076%.
* P from 1367.3 to 1367.6115 d places both filters entirely at the assumed 1.1% depth. Only partial coverage is available for larger periods, ending at 1367.82372 d. Nearly half of the nominal period interval has zero coverage. A duration of 18 h would miss the midpoint entirely. A duration of 24 h would predict a joint 0.455% there. Epoch shifts of ±.004 d move the coverage endpoints oppositely. See coverage.csv, timing.csv and quality.csv.

## What could fool us?

The primary fixed and Kron frame medians suggest 2.11% and 2.21% blue fading, with 0.81% and 0.86% i′. Direct-image i′ yields only 0.09%. Three of 27 matched controls exceed the target in both bands for each of the two primary methods. The blue Kron value is stable to removing one frame or using closer colors. Adding seeing and airmass to the calibration reduces it to 0.60%.

The more specific problem is that the June 2 change varies strongly with comparison-star brightness, even excluding the target. Among the 27 controls, Spearman ρ against G is −0.803 for Kron blue and −0.824 for direct-image blue. None of 32,768 shared label permutations reached even the Kron value in absolute size across any of six aperture/color combinations. This is a post-hoc diagnostic of structure in those stars, with brightness-dependent scatter and selection, not a calibrated discovery test.

June 2 had a blue background of 231 counts/pixel versus a median 19 on control dates. The Moon was 94% illuminated and above the horizon. The direction of the field-wide change is consistent with a known low-background response problem on some LCO cameras. Atmospheric and other detector effects remain possible. See README.md for why the instrument report cannot establish the cause on kb24.

A regression against instrumental brightness and color using those controls gives a blue Kron change of −0.27% and i′ of +0.71%. The five closest comparisons give approximately −1.00% and +0.52%. A per-exposure brightness, color and spatial correction gives −1.35% and +0.54%. Positive means fading. These exploratory reductions disagree with one another and with the uncorrected apparent dip. No model gets privileged because of the sign. See visits.csv, held.csv, stress.csv, bias.csv, bias_summary.csv, surface.csv and scramble.csv.

## Why a negative result cannot close window 5

Across the 15 dates withheld once each, the primary per-exposure ensemble recovered just 7/15 (fixed) and 2/15 (Kron) full-depth injections, triggering on 2/15 and 1/15 unchanged dates. At the midpoint it recovered 2/15 and 1/15 respectively, identical to those null rates. The combined surface fit improves Kron recovery to 7/15 at full depth with 2/15 false triggers. Even there, 1/15 injected nights scored as shallow as the target. None meet the frozen criteria. The independent dates are too few to resolve 1% tails regardless of the 8192 draws per fold. See pooled.csv and sensitivity.csv.

**Next test.** Preserve the full fifth window, including the 2027 February 27 19:47 to March 2 16:58 UTC contact envelope from lifeperiod for the 21 h case with epoch uncertainty. Obtain continuous multi-longitude time series in the same passbands with flanking baseline, comparable backgrounds, linearity checks and brightness-matched reference stars. A single bright-sky night cannot distinguish a percent-level coherent occultation from the observed calibration shifts.
