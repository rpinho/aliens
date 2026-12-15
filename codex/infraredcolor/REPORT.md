# Hestia-2 grew redder as it brightened

**The changing infrared light has the color of something much cooler than the star.** When Hestia-2 brightened, the longer-wavelength band gained more. The color change exceeded that of all 128 comparison stars. Warm dust is a plausible explanation. A simple change in the star's brightness, a spot on an otherwise steady star or a shared instrumental drift is a poor match by itself.

**The optical variability is real too.** In seven observing runs, NASA's TESS telescope saw changes that broadly agree with ground-based observations. No stable period emerged. TESS missed the infrared visits, so it cannot establish whether individual optical dips caused infrared flares. The data give no reason to infer technology.

![The observed infrared flux slope is shallower than a model of a 4700 K star. TESS recorded greater variability than the five comparison stars in five of seven sectors.](color.png)

## What this adds to earlier work

[M. Bulutoglulari's ULKER22 note](https://doi.org/10.5281/zenodo.24761297) identifies this K dwarf as Gaia DR3 5628404318169472, TIC 387517877. Using the brightest NEOWISE visit relative to an early baseline, that note inferred a dust color temperature of 857 K and reported optical fading and a possible optical–infrared anticorrelation. [Paul Barbaste's Hestia report](https://skydex.org/hestia-anomalous-ir-excess-k-dwarfs) adds a SPHEREx spectrum. Both favor natural dust.

Here we use all 17 paired unWISE visits from 2010 to 2020, field controls, a model of both detector responses, and an independent TESS optical time series. The infrared exposures partially overlap ULKER22. The ZTF and later NEOWISE tables come directly from that study. TESS supplies the independent observations in this comparison. This work is exploratory and has no peer review.

## The color of the changing light

At 3.4 and 4.6 μm we measured W1 and W2 on the same passes. The median field change at each visit was subtracted separately in each band. Each control comparison excludes itself and the target. The controls were selected for astrometric quality and coverage. Hestia-2 is redder than all of them, so a color-dependent instrumental effect is harder to exclude than one shared by the field.

| Peak-to-peak change | Hestia-2 | Median control | Largest control |
|---|---:|---:|---:|
| W1 | 0.292 mag | 0.035 | 0.107 |
| W2 | 0.521 mag | 0.052 | 0.145 |
| W1 minus W2 | 0.235 mag | 0.053 | 0.155 |

The uncorrected W2 range is 0.537 mag. The rank correlation of redness with W2 brightness is +0.90. Because W2 also enters the color, we checked against W1 brightness as well (+0.83). The color range remains 0.234 mag using 29 controls within one W2 magnitude, and 0.214 mag dropping the pre-2012 data. It persists in both scan directions separately.

A straight line through the fluxes, minimizing orthogonal distances and allowing a free intercept, gives **ΔW1/ΔW2 = 0.69** in mJy. The two fluxes have a Pearson correlation of +0.98. The absolute scale assumes Vega reference fluxes of 309.54 and 171.787 Jy. For a simple variable component added to constant light, the slope is its effective color.

| Model of the changing light | Predicted or fitted flux ratio |
|---|---:|
| Observed | 0.69 |
| Entire source scaled equally in both bands | about 1.25 |
| 4700 K blackbody | 1.64 |
| Changing area of a 2000–4000 K cool spot on a 4700 K star | 1.75–1.82 |
| 900 K blackbody | about 0.69 |

A monochromatic blackbody approximation gives 881 K. Integrating the WISE photon response against blackbody spectra and the CALSPEC Vega reference gives **899 K**. Omitting any one visit gives 883–919 K, and imposing a ±0.05 mag relative calibration shift gives 866–936 K. These are sensitivity checks, not confidence intervals. The full-sample slope is largely set by the difference between two brightness states. In an exploratory split at 2017 the slopes are 1.10 before and 0.59 after, each with much less brightness range. A unique or constant dust temperature is unwarranted. The simple spot estimates ignore stellar spectral lines and geometry. Multiple variable components, variable extinction and a variable red blend remain possible.

[Visit fluxes](visits.csv) · [Field stars](controlcolor.csv) · [Sensitivity tests](colors.csv) · [Response calculation](physical.py)

## Independent optical evidence

We retrieved 42 [TESS-SPOC](https://archive.stsci.edu/hlsp/tess-spoc) light curves for the target and five nearby stars on the same detector in all seven sectors from 2018 to 2023. Each comparison star is within one TESS magnitude, 7.8–11.5 arcminutes away. We kept quality-zero measurements, took medians in 0.1-day bins and normalized each sector separately. The target's estimated fraction of aperture light is 98.8–99.3%.

| TESS sector | 4 | 31 | 42 | 43 | 44 | 70 | 71 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Target 5th–95th percentile range, % | 2.47 | 0.95 | 1.76 | 1.84 | 1.54 | 0.53 | 0.50 |
| Median comparison range, % | 0.25 | 0.30 | 0.28 | 0.28 | 0.28 | 0.29 | 0.30 |

Hestia-2 varies more than every control in the first five sectors. One control varies more in each of the final two. Subtracting the comparison median light curve leaves similar target ranges. The strongest peaks in corrected photometry span 2.94 to 8.06 days. None meets the [planned recurrence rule](PLAN.md). Raw aperture photometry gives larger ranges, often with trends shared by the controls, and peaks at the search boundary in the first two sectors. The [Gaia classifier](dr3_c.csv) lists SOLAR_LIKE but the [DR3 rotation table](dr3_r.csv) has no matching row. Evolving spots or irregular obscuration remain viable. Sector normalization and processing can suppress slow changes.

For a cross-check we paired the target's unflagged ZTF data to TESS within 0.15 day, consolidated by night, and removed each sector's median. On 56 paired nights ZTF r and corrected TESS flux have rank correlation +0.62, versus −0.12 to +0.17 for the target's ZTF data paired with neighboring TESS stars. Dropping one sector at a time gives +0.54 to +0.74. The raw TESS aperture result is +0.58. In ZTF g the corrected TESS comparison is weaker at +0.40 on 54 nights, close to the highest control at +0.38. Restricting to the predominant ZTF field gives +0.52 in r and +0.41 in g.

[Sector fits](sectors.csv) · [Paired nights](paired.csv) · [Control correlations](correlation.csv) · [One field only](correlation452.csv)

## Timing limits

The closest usable TESS bin to the published NEOWISE visits was **14.7 days away**. Sector 4 ended about 37 days before ULKER22's December 2018 dip. No TESS sector here covers the reported 2025 fade.

Using ZTF alone, 10 NEOWISE visits have at least three nights per filter within ±10 days. W2 brightness and optical brightness move in opposite directions (rank correlation −0.87 in g and −0.90 in r). Removing a linear trend and a two-season indicator before computing the rank correlation gives −0.73 and −0.81. The corresponding adjusted values weaken to −0.51 and −0.47 for ±30 days. There are only ten possible cyclic shifts in the narrow sample, including the observed alignment, and ZTF field calibration and saturation remain concerns. This supports revisiting the published trend, without establishing a lag, a specific mechanism or an independent confirmation of its reported statistical strength.

[Overlap plan](PAIRS.md) · [Windows](windows.csv) · [Single-field windows](windows452.csv) · [Data provenance and credits](provenance.md)

## Reproduce offline

With Python 3, NumPy and SciPy in a working copy, run the following. Matplotlib is optional for `python3 chart.py`. The optional original file retrieval steps are in the provenance notes.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B replay.py
```
