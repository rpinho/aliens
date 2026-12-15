# Hestia-2. A stationary source near the star’s 2019 position can hide

**The infrared changes are compatible with the star, but a variable background source aligned near the star in 2019 is still plausible from these data alone.** At 4.6 μm (W2), a distant source supplying the entire observed increase over a steady minimum would contribute 31.4% of total light at the peak. With the appropriate sky alignment that source would leave only 35 mas RMS of predicted motion after the two scan offsets are removed. Our direct pixel test could not reliably recover such a signal.

This private analysis uses 231 frames in each WISE band (462 total) over 20 NEOWISE visits in 2014–2024. Earlier studies compared measurements through 2020 against 50% blends, followed W2 motion across a gap through 2024, or tested an emitter fixed at the star’s 2010 position. Here the source can be dark at the faintest visit, and the sky position is free. The overlapping archive includes the rise, plateau and return. No evidence for technology or any particular emitter follows.

## W2 calibration

Of 228 on-detector target stamps, 135 passed both position estimators with ≥10 comparison stars. Median visit residuals are corrected for the Gaia track and local field offset. The fitted variable-light displacement is **0.135″** in the Gaussian fit or **0.147″** in the windowed moment fit. The corresponding peak centroid shifts are only 42 and 46 mas. Among 97 reference stars 58 and 56 had equal or larger fitted displacements, as did 17 and 18 of 40 references with at least half the target’s median S/N. There is no detection.

Distances below are in arcseconds from a special *fixed sky location*, 0.371″ ahead of the Gaia 2016 position along its motion. This is near the stellar position in mid-2019. It minimizes the residuals of a stationary source whose only contribution is the flux above the minimum, under a linear centroid model. It is not an identified sky object or an astrometric confidence center.

| Displacement from this position | Empirical Gaussian triggers | Empirical moment triggers |
|---:|---:|---:|
| 0.00″ | 1/49 | 1/49 |
| 0.50″ | 11/49 | 11/49 |
| 0.70″ | 33/49 | 34/49 |
| 0.80″ | 44/49 | 42/49 |
| 1.00″ | 48/49 | 48/49 |
| 1.50″ | 49/49 | 49/49 |

Direct cubic PSF injections reached ≥85% recovery in both fits at the **0.80″ tested offset**, equivalent to 0.251″ peak displacement per idealized flux weighting. This is a sampled sensitivity, not a sharp exclusion boundary. A different Fourier-shift interpolation scored 43/49 Gaussian at 0.70″ and 46/49 at 0.80″. In that challenge 48/49 triggered for a stationary source fixed at the star’s 2010 position but only 38/49 for a fixed 2026 position. If only half the varying light were stationary, the idealized required distance would double. That extrapolation is unvalidated. It is not a general statement about motion, source brightness or blend separation.

W2 Gaussian offset cut 0.551″ from 48 calibration stars with 1/49 held-out null triggers. The common split gives moment cut 0.523″ and 1/49. A separate initial moment split gave 3/49 and failed, so the moment estimate remains secondary. A one-at-a-time removal changes the Gaussian displacement to 0.106–0.173″. Replacing the earliest overlapping photometry with unWISE gives 0.121″ and a parallax correction gives 0.135″. Splitting individual exposures by predicted detector phase gives 0.111–0.366″, too much variation for a precise localization.

## W1 and the color comparison

At 3.4 μm (W1), 164 of 226 target stamps passed over the same 20 visits. The variable share peaks at 19.68%. The alignment that minimizes the modeled motion lies 0.355″ ahead of the star’s 2016 position. The residual motion at this point would be 22 mas RMS. The Gaussian fit gives **0.045″** displacement, equivalent to only 9 mas at peak. Of 249 field stars, 240 showed at least this much displacement. The moment fit gives 0.074″, exceeded or matched by 230/249.

The Gaussian cut of 0.636″ gave 4/125 false positives. Cubic injections triggered at 0.50″ in 29/125 cases, 0.70″ in 65, 0.80″ in 86, **1.00″ in 112**, and 1.50″ in all 125. That makes 1.00″ the smallest tested offset to clear 85% recovery, equivalent to 197 mas peak shift. The moment fit triggered in 115/125 at 1.00″ with 5/125 false positives. Fourier interpolation raised Gaussian recovery to 122/125 at 1.00″.

If forced to arise from a single fixed source, the two bands would place it 0.194″ apart in the Gaussian fit and 0.224″ apart in the moment fit. With matched visit coverage, 45/82 and 42/82 control stars respectively had differences at least this large. This comparison fails to distinguish a common source from unrelated centroid noise. Neither estimate localizes a companion.

## Calculation and controls

Take the measured fraction above minimum in each visit as f = 1 − min(F)/F. For star motion μ and time t since 2016 the ideal sky residual is f(R − μt). Remove the mean for each scan direction separately (operator P). The least squares displacement from the two measured residual coordinates y is d = (Pf)ᵀ Py / ‖Pf‖². Under the model d = R − R_eff, where R_eff = μ(Pf)ᵀ P(tf) / ‖Pf‖². The quoted peak shifts multiply ‖d‖ by max(f). They omit the separate motion component. Each detector test shifts the star’s own measured profile by the projected separation and adds the copy at relative flux f/(1 − f). Directions in the displacement tests vary randomly across stars. Noise and pixel sampling are shared with each original star.

The signed-motion test failed. Its Gaussian score exceeded the decision threshold on 10/97 W2 and 40/249 W1 controls. W2 recovery in the most evasive case dropped from 44/48 ideal Gaussian profiles to 36/48 real profiles. A second calibration still triggered on 3/49 W2 and 10/125 W1 null stars. These exceed the preset 5% tolerance. We left the target’s signed-motion scores unused, including trials with a nonzero faint-state contribution. The displacement test has separate controls in validation1.csv and validation2.csv. Counts in the inject files refer to the signed statistic.

Independent WCS conversion agreed to <0.001 mas in both bands. For each band 16,384 synthetic trajectories reproduced the two-dimensional formula to <10⁻⁷ mas. Independent ordinary least squares confirmed both target displacements. The code also tests 32,768 bootstrap draws and same-scan epoch permutations, 8,192 perturbed photometric series and direction reversal. Sampling limits matter. Even assuming independent stars, 44/49 implies a 95% binomial interval of 78–97%. The real frames share reference errors. See CHECK.md for assumptions, DATA.md for provenance and sh replay.sh for the offline check.

## Next discriminating observation

An old unWISE visit in January 2011 reports 11.75 mJy in W2, below even the 2016 minimum of 12.88 mJy in the same catalog. If the difference survives field calibration, a steady star capped by the 2011 flux would require a stationary source to supply at least 8.8% of the 2016 light and 38.1% at the 2019 peak. This would break the zero-at-minimum assumption. Cross-calibrated higher-resolution imaging at 3–5 μm while the source is bright could test the fixed 2019 location against the independently propagated Gaia position. A star and background emitter both varying, or an unresolved co-moving companion, can evade this simple test.
