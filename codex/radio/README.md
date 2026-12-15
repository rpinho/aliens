# The Green Bank line at 1,439.0677 MHz

**A fit using only the three on-target scans from June 13 put the three off-target peaks within 4 Hz.** Their signed discrepancies were +1.90, −0.99 and −3.77 Hz. The telescope moved 3.14°, 3.63° and 4.32° away from the second target in those scans. The same calculation on the May 9 observation gives discrepancies of −78, +177 and +236 Hz. These are exploratory reanalyses of selected peaks. They do not establish that one transmitter produced both observations.

## What the data support

The first pointings at HIP 54677 and HIP 103388 were 138.897843° and 35.297824 days apart. Later peaks were 40–99 Hz below the first May track peak. One of six June scans passed the primary hit search. The secondary track search found a peak following the line in all six. For the weakest scan, HIP 102362, the fit to June's on-target peaks alone places the brightest bin of each of the first 12 integrations within one channel of the rounded prediction in a 4,001-channel slice. The last four integrations miss and have sharply increased broadband power. Native channel spacing is 2.8355 Hz.

The June off-target continuity and nearly repeated frequency favor local interference. The original [Price et al. paper, Appendix A](https://doi.org/10.3847/1538-3881/ab65f1) discusses a similar event involving HIP 103388 for Fig. 7(a), and reports interference within 40 Hz of the Fig. 7(b) frequency. This extra six-scan check concerns 7(b). It came after the frozen classification, which remains unexplained by that rule. The source has not been located.

## Independent measurements

I retrieved four on-target scans from the [Breakthrough Listen archive](https://seti.berkeley.edu/opendata) by HTTP range reads of 210,143,462 bytes in total. For each of the 16 integrations in each scan, the brightest channel in a 4,001-channel slice agreed with the brightest in a 201-channel slice. Both windows were centered near 1,439.067680 MHz. No drift correction or result from the original detector was used to choose the row maxima.

| On-target scan | Fitted midpoint, MHz | Raw slope, Hz/s | Difference from release, Hz |
|---|---:|---:|---:|
| May 9 first | 1,439.06771410 | −0.04150 | +0.18 |
| May 9 last | 1,439.06762886 | −0.06074 | 0.00 |
| June 13 first | 1,439.06767494 | −0.02921 | +0.71 |
| June 13 last | 1,439.06762726 | −0.04567 | −1.59 |

Both tracks steepen. Their mean slopes inferred from the first and last raw midpoints are −0.05176 and −0.03472 Hz/s. Changes in the within-scan slopes divided by elapsed time are about −11.68 and −11.99 microhertz per second squared. That numerical closeness is fragile. Allowing independent half-channel errors in each row changes the inferred curvature by up to 18.0 and 21.6 microhertz per second squared. These are deterministic sensitivities. With only two selected observations and no matched control population, there is no calibrated probability that this similarity is unusual.

## A test over the entire sky

I used [JPL Horizons](https://ssd-api.jpl.nasa.gov/doc/horizons.html) DE441 geometric vectors in ICRF, negating its Solar System barycenter velocity relative to Green Bank to obtain the observatory velocity. The two fixed pointing directions predict −25,720.9 and −32,685.9 Hz between catalog scan starts, within 1 Hz of the Astropy results. The expected shifts at the nominal midpoints are −25,685 and −32,717 Hz. A different sky direction could yield a small inter-date offset. **Frequency separation alone cannot exclude all directions.**

A stronger check combines just the first and last on-target peaks at each epoch. Let V be Green Bank's barycentric velocity multiplied by the reference frequency divided by the speed of light. A constant barycentric carrier and a fixed direction predict

    f_i = C + V_i · x

where C is its constant frequency and x is a fixed unit direction multiplied by C divided by the reference frequency. We allow |x| up to 1.001, wider than required by the observatory velocities here. This is a first-order Doppler model.

Let A and B be the changes in V from first to last ON scan on each date divided by the elapsed seconds. Let D be the change in V between the first ON scans of May and June. Form

    U = (A + B) / 2
    k = (U · D) / (D · D)
    Q = U − kD

Apply those same operations to the four scalar frequencies to get S, the average of the two within-date slopes minus k times the cross-date difference. The constant C cancels. The model requires |S| ≤ 1.001 |Q|. For the independently extracted centers, |S| is 0.043209 Hz/s, while the upper bound is 0.017341 Hz/s. Dividing the excess by the sum of the absolute frequency weights gives a lower bound of **19.37 Hz on the largest of the four required frequency adjustments**. This exceeds six native channels. For the release's four track peaks the analogous bound is 18.71 Hz. Using every scan start or every scan end instead of the midpoint yields 18.86 or 18.55 Hz.

This is a necessary condition for one steady carrier, conditional on associating those four peaks. It excludes no drifting, accelerating or intermittently retuned emitter by itself. Unrelated emitters, instrumental offsets and misidentified peaks remain possible. The calculation does not identify a transmitter or prove a terrestrial origin. The frequency errors have no calibrated sampling model.

## Reproduction and provenance

Run `python3 verify.py` in the extracted directory. Python's standard library suffices. The expected output is [result.json](result.json). The analysis reads stored geometric velocities, released peak estimates, archive metadata, 64 independently extracted on-target brightest bins and 16 off-target row summaries.

- [signal.json](signal.json) is the unaltered post-hoc table from Ricardo Pinho's [radio release v1.0.1](https://doi.org/10.5281/zenodo.25146855), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [archive.json](archive.json) contains the matching twelve Breakthrough Listen records selected from the release's API cache. Their URLs identify the observations.
- [horizons.txt](horizons.txt) is JPL's saved response. [query.txt](query.txt) and [horizons.py](horizons.py) record the exact public query. Three samples per scan are at nominal start, +144 s and +288 s. The raw test uses quadratic interpolation near the midpoint and the actual HDF5 start plus half of 16 × 17.986224128 s. One raw start differs from its catalog entry by one second.
- [recover.py](recover.py) optionally regenerates the four `peaks-*.json` files from the public HDF5 files in a fresh directory containing archive.json. It skips existing outputs and requires NumPy, requests, h5py and hdf5plugin. It caps the response bodies at 240 MB. Each output includes a SHA-256 digest of the uncompressed numeric slice.
- [weak-rows.csv](weak-rows.csv) was computed with [extractweak.py](extractweak.py) from the earlier referee's local raw HIP 102362 slice. [weak-meta.json](weak-meta.json) records its file hash, central channel and time and frequency increments. The original local array is not redistributed. Its extraction corresponds to the fourth June URL, all 16 rows, polarization index 0, inclusive channel range 171819987–171823987.
- The wider [89-item audit](https://doi.org/10.5281/zenodo.25153152) combines 59 radio, 24 infrared and six 3I/ATLAS entries. Its 67 checked entries comprise 37 radio, 24 infrared and six 3I entries. These numbers do not describe a single uniform radio experiment.
