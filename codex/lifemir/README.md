# Can WISE localize Hephaistos F's 12 μm excess?

**No. A source on the star and a source at the previously published 12 μm centroid differ by only 0.70″. At the catalog brightness, the two WISE tests identified an offset that small in just 14% and 16% of simulated examples at a nominal 1% false-alarm threshold.** The full sample's best fit lies farther north, but that direction reverses when the images are split in time. There is no evidence here for technology.

## Archive coverage

The locked [plan](PLAN.md) and [image rules](LOCK.md) use Gaia DR3 2956570141274256512 and the two [Ren et al. table 5 positions](https://arxiv.org/abs/2607.03619). I checked both WISE positions and the star's propagated 2024.7 position. All are inside a 2″ span.

* [ESA Sky](https://sky.esa.int/) exact MIRI imaging and spectroscopy footprint searches returned zero at each coordinate. The [MAST](https://mast.stsci.edu/) JWST center count is zero in the roughly 0.4° box. Failed and timed-out requests are retained and do not count as negative evidence.
* [ESO](https://archive.eso.org/) lists only VIRCAM imagery and catalog measurements for the three footprints. No observations with maximum wavelength beyond 8 μm were centered in the box. [IRSA](https://irsa.ipac.caltech.edu/) shows WISE and IRAS as the only matching imaging instruments covering the requested mid-IR wavelengths. IRAS cannot separate this pair. AKARI's IRC point catalog has no entry within 1′. [Gemini](https://archive.gemini.edu/) required login. That search remains incomplete.
* These findings apply to the queried collections and indexed footprints. Proprietary programs, archive omissions and other instruments are possible. The [previous Euclid experiment](../lifelong/README.md) tested much shorter wavelengths.

## Independent reductions of the 2010 images

[WISE coverage](coverage.txt) includes 20 nominal exposures over 1.39 days and 15 three-band cryogenic exposures about 191 days later. The star moves only 0.012″ in the gap. The same WISE data can contribute to earlier catalog and coadd results. This is an independent analysis, with no independent telescope confirming the W3 position.

I used full-frame intensity images at 3.4 and 12 μm, propagated Gaia positions, detector coordinates including distortion, and 23×23 pixel patches. The strict all-finite criterion left at most one usable pair per star. [Before successful fitting](MASKS.md) I retained full patches with ≥90% finite values, ≥72/81 valid fitting pixels and all central nine pixels finite in both bands. The two fitting methods are a fixed-width Gaussian and a radial empirical profile from bright controls. The models project out a local plane using valid pixels, normalize each image by local sky scatter and account for per-frame calibration. Fitted centers are constrained to ±4″ per coordinate. Scores are signed matched amplitudes in units of modeled sky noise, with no trials correction or claim of Gaussian significance.

| Result | Gaussian | Empirical |
|---|---:|---:|
| 13 nominal pairs, W3 score at star | 4.34 | 4.54 |
| Same images at published W3 center | 4.61 | 4.87 |
| W3 minus W1, projected along published shift, corrected for 69 controls | +2.22″ | +2.02″ |
| First seven pairs | +2.17″ | +1.89″ |
| Last six pairs | −2.10″ | −1.90″ |
| Five later pairs, W3 score at star | 0.78 | 0.83 |

One of 38 similar-brightness controls had at least the Gaussian absolute offset. Three matched the empirical one. Their W3 catalog signal-to-noise range was 5–10. This is neither a clean background detection nor a dependable location. The halves disagree and the late fitted centers reach a search boundary. Removing the W1 coverage requirement gives 14 nominal W3 measurements and retains the reversal. Relaxing the mask rule also gives similar nominal offsets. Requiring zero nominal mask bits on all fitted pixels by removing every flagged pixel gives scores within 0.01 of the originals. [Native quality checks](qcheck.txt) · [Relative positions](relative.csv) · [All fits](fits.csv) · [Alternate cuts](loose_relative.csv) · [W3 only](w3only.csv)

## Can the instrument separate the hypotheses?

I compared the difference of two unit-normalized spatial templates on real displaced sky patches. [Simulation protocol](TESTS.md). The two PSFs use the same observations. Each trial normalizes injected brightness to a fixed formal matched signal, which is an approximation to catalog S/N. Blank positions include natural background structure. Filling isolated missing background pixels with local draws, projecting through actual target masks and the reuse of nearby blank positions all affect the result.

The source position is assumed known in this test. For each case 4096 draws set the 99th percentile on-star threshold, and 4096 test it. The nominal coherent-background check resamples 561 eligible offset positions. Those overlap, so there are far fewer independent examples than draws. Both nominal matched-profile cases have under 1% held-out false positives. At S/N 5.7 only 14.1% (Gaussian) or 16.3% (empirical) of offsets were correctly detected. Shuffling the sky positions independently by frame reduces both to about 8.6%. Even choosing the closer template without the false-alarm threshold gives only about 68–71% correct. The Gaussian ideal known-signal model predicts about 71%, verified independently against simulated Gaussian noise. The same pipeline at S/N 25 recovers 98.5% for the Gaussian case. At the original brightness, increasing the shift to 2″ gives 74.5% power, to 4″ gives 99.6%, along this particular direction. [All injected, shuffled and adverse cases](injections.csv)

These are sensitivity checks. The data cannot place a general bound on source distance. A nearby stationary galaxy might contribute only part of the flux. A second component, diffuse background, time variation, nonradial PSF or a source radiating in W1 too could change the inference.

## A direct discriminating observation

At epoch 2027.0, in the simple scenario where the published 12 μm peak is a fixed object supplying all the light, it would lie 0.234″ east and 0.897″ north of the propagated star. The separation of 0.927″ corresponds to about 2.38 times the [in-flight F1130W image width of 0.390″](https://jwst-docs.stsci.edu/jwst-mid-infrared-instrument/miri-performance/miri-point-spread-functions). The full [forecast](future.csv) varies the flux share. The old position is uncertain, so search a surrounding region and include the star itself. If the stationary source instead sat exactly on the 2010 star, the forecast separation is only about 0.40″.

An unsaturated 10–15 μm measurement with astrometric reference stars would be decisive for some of these cases. For two known positions separated by 0.927″ and unbiased Gaussian position errors, projected total error below 0.257″ gives 90% power at a one-sided 1% false-positive threshold. That calculation ignores the old-center uncertainty. A source with flux share 0.4 would be about 0.67 times the stellar flux under a two-source model. Use artificial sources at this and fainter contrasts across the old-center uncertainty region to validate actual recovery. A centroid is insufficient if both components contribute. The measurements here do not predict count rates or observing time.

## Replay

Use `sh replay.sh` with Python, NumPy 2.5.5, SciPy 1.18.1 and Astropy 8.0.3. Provide an optional raw-directory argument to verify the 70 intensity frames and 40 nominal quality masks and rebuild the patches. [Frame URLs](raw.json), [mask URLs](quality.json), [metadata](meta.json) and [survey query records](queries.json) are saved. A failed form of the frame geometry query returned XML with HTTP 200. That file is preserved as archive/frames.csv, explicitly checked as an error and superseded by the ObsCore exposure search, then the metadata query. Coadds are excluded via scan identifier checks. The four-band and later three-band images are from NASA/IPAC IRSA. Gaia, ESA and DPAC supplied stellar data. No changes to earlier analyses or releases.

A preliminary query named proof0–2 was routed to IRSA, which does not serve as our MAST coverage check. The saved URLs document this. The successful MAST center query is archive/mastcheck.csv. The six ESA footprint counts supply the exact imaging and spectroscopy checks. Neither the failed MAST compound queries nor their earlier IRSA equivalents are used as footprint evidence.
