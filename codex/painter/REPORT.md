# Green Bank · A radio candidate the audit missed

**The telescope turned 4.23° away from HIP 116215. A faint trace was still there.** The three on-star observations predict where to look as the frequency changes. In the first comparison pointing, none of 4,096 shifted tracks carried as much normalized power. In the second, five did. The third was inconclusive. This favors interference. The source remains unknown.

[Painter and colleagues, section IV.1](https://arxiv.org/html/2412.05786v1) already favored interference, citing a similar signal when observing HIP 22044. The new evidence here comes from looking **between** the three visits to HIP 116215. We were unable to verify their separate HIP 22044 comparison in a sparse sample.

![Six original spectra aligned on the predicted frequency, and ranks in the three comparison pointings](offtrack.png)

## How this candidate got missed

The [radio audit](https://doi.org/10.5281/zenodo.25146855) looked for P24-06 in a receiver category that excluded a Green Bank observation on 15 April 2017. Its third referee found that scans 38 through 43 in session AGBT17A_999_44 actually cover 1,814.54601 MHz, the paper's reference frequency. The [amendment A7](https://github.com/rpinho/breakthrough-listen-soi-rfi-battery-2026/blob/main/FREEZE_AMENDMENTS.md) records this. The pointings, their dates and receiver coverage agree. Matching the exact signal also depends on the published frequency convention, and we have no original track file.

The study below is an exploratory extension of the radio analysis. It does not rerun all of the original tests or change the [published audit](https://doi.org/10.5281/zenodo.25153152) of 67 items. The prior referee saw exploratory peaks in this sequence, including one near the expected first comparison frequency. The first ranking test and the wider recheck reuse these observations. Neither is blind or independently peer-reviewed.

## The prediction and its limits

I fitted a straight line within each on-star scan with no off-star points in the fit. Scans 38, 40 and 42 had their strongest tracks **581.2, 452.7 and 363.3 Hz above** the printed frequency at their midpoints. Fitted slopes were −0.192, −0.132 and −0.172 Hz/s. Painter et al. report −0.212 Hz/s. The slopes and frequency differ enough that the association should remain qualified. The predicted comparison frequencies come from connecting successive midpoints and extending the last segment. The primary three-channel window spans 8.38 Hz.

| Comparison scan | Offset from HIP 116215 | Near controls at least as high / 1,182 | Wider controls at least as high / 4,096 |
|---|---:|---:|---:|
| 39, HIP 115126 | 4.23° | 0 | 0 |
| 41, HIP 115401 | 3.92° | 2 | 5 |
| 43, HIP 115404 | 2.45° | 302 | 1,330 |
| All three together | | 0 | 0 |
| Last two only | | | 25 |

The first two pointings sit between measured star frequencies. The third requires extrapolation, which is less reliable if the frequency drifts nonlinearly. With a quadratic through the three midpoints the local counts change to 16, 6 and 13 of 1,182. The combined count stays at zero. A one-channel window weakens the second comparison to 146 of 1,182. The individual conclusions depend on the model and bandwidth. [All window widths and track models](alternates.csv)

**Adversarial checks.** I re-read all 48 comparison integrations from the public archive and verified that the inner 7,000 channels matched the earlier slices exactly. Extending controls to ±732 kHz and changing to local sideband normalization yielded the last column. Removing the strongest scan left a pooled score above 4,071 of 4,096 controls. Limiting each individual channel's contribution to ±3 changed the count from 25 to 21. The first scan had most of its excess in the first half. The second scan contributed in both halves. These are empirical ranks within correlated data after selection. They cannot be converted to a false-alarm probability for an entire survey. [Full sensitivity checks](broad.csv) · [Comparison plan](BROAD.md)

A second method took each integration's brightest single channel within ±1,600 Hz, with no earlier line estimate. Robust fits put all 16 peaks in each of the first two star scans and 12 of the last 16 within three channels of the respective fitted tracks. The predicted comparison power then exceeded all 1,182 nearby controls in the first and second pointings. This checks the estimator on the same data. [Raw peak estimates](individual_peaks.csv) · [Alternate fits](robust.csv) · [Comparison power](robust_off.csv)

## Two new checks that did not replicate

* In four neighboring scans outside this six-scan sequence, I sampled six of the 16 time integrations of each. The fixed extrapolation ranked behind 1,007 of 1,182 shifts. Allowing a common offset up to 12 channels still left 696 controls at least as high. The [planned continuation test](PLAN.md) failed. The closest of these four pointings is 17.45° from the star.
* The [HIP 22044 query](https://seti.berkeley.edu/opendata/api/query-files?target=HIP22044&telescopes=gbt&file-types=hdf5&grades=fine&limit=500) returned seven scans on three dates. Four sampled integrations per scan gave maximum scores from 3.90 to 4.24. None reached the threshold of 8 for retrieving further rows. We cannot tell which observation or frequency range gave the published comparison. Sparse sampling and a narrow search do not exclude a real recurrence. [Scan fits, IDs 100–106](fits.csv) · [Archive records](other.json)

## A separate physical check

Over 697 seconds the first two on-star midpoints shift by −128.52 Hz. The single-channel estimator gives −128.30 Hz. For an emitter at rest relative to the solar system barycenter, Green Bank's motion predicts −80.19 Hz toward the star. Even choosing any fixed direction gives at most **99.72 Hz** of absolute change under this model. That bound follows from the length of the difference between the two mean velocity vectors, multiplied by frequency and divided by light speed. The first-to-last measurement is −217.93 Hz, compared with a maximum of 196.85 Hz. [Inputs](velocities.csv) · [Differences](doppler.csv)

This tests a steady carrier with a fixed direction under first-order geometric Doppler shifts. It assumes that each fit follows the same feature. Source acceleration, intrinsic frequency changes, unrelated lines and instrumental effects remain possible. A sidelobe measurement alone cannot locate a transmitter. The next useful check is the authors' exact HIP 22044 observation and corresponding track coordinates, followed by an independent extraction with those settings fixed.

## Reproduction

Use a working copy. Python 3 and NumPy suffice for all reported calculations from saved data.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B replay.py
```

The [archived observations](archive.json) come from the [Breakthrough Listen archive](https://seti.berkeley.edu/opendata) and [session query](https://seti.berkeley.edu/opendata/api/query-files?target=%25&time-start=57858.49&time-end=57858.70&telescopes=gbt&file-types=hdf5&grades=fine&limit=500). Each native integration lasts 18.253611008 s and channels are 2.7939677 Hz apart in decreasing frequency order. Use header start times, as archive times differ by up to one second. Each grid search tests every channel center within ±1,600 Hz and slopes from −0.4 to +0.4 Hz/s in steps of 0.004. Sum over nearest channels centered at each integration midpoint, then divide by the square root of the number of terms. Near controls shift by 50 to 3,000 channels each way in steps of 5. Each row uses its 7,000-channel median and 1.4826 times its median absolute deviation as the noise scale. Inline scores are diagnostic only.

Wider controls shift by 128 channels from −262,144 to +262,144, excluding zero. Each uses the median and scaled median absolute deviation of the surrounding 8–56 channels on each side. The three data files named controls store center powers and sideband statistics for all tracks, plus the complete sidebands for every 64th track. The replay checks those and the underlying unshifted rows. Three check text files log public byte ranges and hashes. The optional commands below can fetch new source slices in a separate working copy. They require requests, h5py and hdf5plugin and transfer about 660 MB. The original six narrow slices were reused from the earlier referee's extraction. Fresh downloads here were limited to the 11 additional observations, the comparison-scan validation and headers.

```sh
python3 retrieve.py --refresh
python3 pack.py
python3 broad_fetch.py
cp ../raw/controls*.npz ../raw/check*.txt .
python3 replay.py
```

Optional `python3 velocity.py` regenerates observatory velocities with Astropy's built-in ephemeris and offline Earth orientation table. The saved values were generated with Astropy 6.1.7. Optional `python3 chart.py` renders the chart with Matplotlib.
