# Parkes recorded the same kind of drifting radio signal 22 days apart

The earlier P20-09 audit stopped at three eligible observations. The [published panel](https://doi.org/10.3847/1538-3881/ab65f1) of HIP 113368 matches the sixth, on 16 July 2017. The fourth, on 24 June, also shows a strong line. This follow-up leaves the original scorecard unchanged. The authors already favored radio interference.

[Source details and offline reproduction](SOURCES.md) · [Initial test](PLAN.md) · [Masked comparison](SECOND.md) · [Track criterion](TRACK.md) · [Second line](COMPANION.md)

**A second line repeats 9,843 Hz lower on both dates.** The two signals brighten and fade together within scans. Both main tracks appear even as the telescope switches between the target and its reference positions. This is consistent with interference. The observations cannot identify the hardware or transmitter responsible, or classify every source in the beam.

## Checking the date

A search of the first panel alone failed our original test. The first four sampled rows produced correlations of 0.999985 in July and 0.714936 in June, above the wrong-date ceiling of 0.50. We retained this failure. With the July orientation and offset fixed, we hid the bright line and compared the background pixels in all five subsequent panels. July gave correlations of at least 0.999918. June never exceeded 0.029. The matching background distinguishes the published data from a recurring feature. Only two dates received the full six-scan comparison.

## Testing the two lines

| Measurement | June 24 | July 16 |
|---|---:|---:|
| ON-selected slope, Hz per second | −0.0170 | −0.0481 |
| Lowest held-out OFF score | 1.588 | 2.747 |
| Best companion offset, channels | −3,523 | −3,523 |
| Correlation of translated power cells | 0.438 | 0.573 |
| Correlation of integrated power after removing scan means | 0.794 | 0.824 |

The fit used three target scans. The score is a clipped, locally scaled power average, with a 0.35 minimum for each reference scan. The July offset was exploratory. The same 17-channel search in June returned the same optimum. None of 2,048 nearby offset neighborhoods per date matched the cell correlation. Overlapping windows and selection preclude a false-alarm probability. Across 2,048 planted examples each, both the track and pair tests recovered all injections and accepted zero noise or scrambled controls. Noise-only trials cannot represent every interference process.

The header declination conflicts with the published coordinate by 4,482 arcseconds. The ON/OFF separation in the headers is 0.5°. Actual pointing is uncertain. Under either listed direction, a constant sky carrier would shift by roughly 73–74 kHz between dates with Earth's motion. The two observed tracks begin within 23 Hz of each other. This check assumes the same emitter and a fixed emitted frequency. Source acceleration and intentional retuning could invalidate it. Raw frequency increases with channel index. The fitted drifts are negative despite the positive sign in the earlier scorecard.

Run `sh verify.sh` offline with Python 3.12 and NumPy 2.5.5. See [computed results](results.json). No material here changes the frozen published verdict.
