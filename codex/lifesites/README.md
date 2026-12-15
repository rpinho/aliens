# A two-site geometric test for the January 2027 possibility

The January row in [Madurga-Favieres et al., Table 1](https://doi.org/10.1093/mnras/stag1273) gives mutually inconsistent time spans. Its dated UTC endpoints are 24 hours 28 minutes 48 seconds apart, its printed BJD endpoints span 48 hours, and the gap column says 23 minutes. The period and epoch instead imply a possible **midpoint on January 15 at about 23:05 UTC**, conditional on the 1345.648-day period. This is one model, not a prediction that an event will happen. The paper's definition of a gap need not equal the duration of a transit.

Adding twice the period to 2458730.164 gives BJD TDB 2461421.460. Treating ±0.008 d in period and ±0.004 d in original timing as bounds gives ±28.8 minutes in the center. These are scenario limits, not a measured confidence interval. For a 21-hour dip the contact envelope runs approximately **January 15 12:06 to January 16 10:03 UTC**. Calculations use the companion time table in input.csv from the independent lifeperiod analysis. UTC assumes no intervening leap second. No external communications or bookings.

### Minute-by-minute geometric test

Illustrative positions only, ignoring atmosphere, local horizon, weather, aurora, moonlight, actual telescope availability, maintenance, sensitivity, readout and site access. Target at least 25° up, Sun below −12°. January midpoint envelope rounded outward to ±29 min. Times below rounded to the minute. Overlap between the Arctic locations can bridge the break in Eureka. The union is a post hoc check, not a forecast of data availability.

| Approximate location | January UTC coverage within the envelope |
|---|---|
| [Teide, Tenerife](https://astro.physics.ucsb.edu/facilities/) | None. Peak star elevation in this darkness 20.5°. |
| [McDonald, Texas](https://astro.physics.ucsb.edu/facilities/) | None. Peak 22.4°. |
| [Svalbard, 78.148° N, 16.043° E](https://eprints.soton.ac.uk/496913/1/Herlingshaw_24-KHO_highlights.pdf) | January 15 13:51 to January 16 08:17. |
| [Eureka vicinity, 80° N, 86° W](https://www.candac.ca/temp/closure/PEARL%20Closure%20Media%20Release%20-%20EN.pdf) | January 15 12:06–16:11 and January 15 19:38 to January 16 10:04. |

The union covers all 1,319 sampled instants. Tighten to a 30° target and the Sun below −18° and it covers 1,125. Relax to 20° and −6° and short windows appear at Teide and McDonald. The alternate late-February/early-March period gives 2,725 of 4,153 instants for the same Arctic union under the primary rule. The grid files are coarser latitude/longitude diagnostics at 10-minute intervals. No site is guaranteed to observe either event. The projections exclude any estimate of false-positive rate for actual light curves.

Run `sh replay.sh` in work/ir_late/env with NumPy and Astropy. Results in sites.txt list passing minutes, trials with both endpoints visible, trials with continuous visibility, strict minutes and relaxed minutes. Random midpoint draws (8,192 per site, uniform minute grid) only test geometry. The January union additionally checks all 59 integer center shifts. An independent horizontal coordinate transform on 4,096 random sky directions and solar positions agrees within 0.003°. Shifted hour angles, ideal and impossible masks provide controls. Direct transforms share the Earth ephemeris and do not independently validate it.
