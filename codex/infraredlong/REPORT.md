# Hestia-2 at 12 and 22 microns

**The 12 μm light landed 0.052 arcseconds from where Gaia places the star in 2010.** Of 34 comparison sources, 30 had larger offsets. At 22 μm, a much wider range of positions is plausible. We still have only one useful observing period at these wavelengths. A background source nearly aligned in 2010 could explain some or all of the excess.

**The next measurement could distinguish those possibilities.** By January 2027, the star should be 1.75″ from its 2010 position. The two simple predictions for where to find the 12 μm excess differ by about 1.70″. That is more than four image widths with Webb's MIRI camera at 11.3 μm. This is a follow-up target for studying the source of the light. Ordinary dust remains plausible and there is no evidence here for technology.

![Comparison of the measured 2010 residual with 34 field sources, and predictions for January 2027 under stationary and co-moving hypotheses.](sky.png)

## What was measured

[The earlier audit](https://doi.org/10.5281/zenodo.25147066) found a strong excess for Gaia DR3 5628404318169472, also called Hestia-2. Its optical residual image was saturated. A separate check showed that the 4.6 μm position moved with the star. Here we refit the long-wavelength pixels independently of the multi-band position used by the AllWISE catalog. These are different measurements on the same WISE mission data. An independent instrument has yet to verify the association.

We measured the center of the combined light in [unWISE tile 0440p060](https://unwise.me/data/allwise/unwise-coadds/fulldepth/044/0440p060/) using a Gaussian with a free center, amplitude and flat local background. The [nominal image widths](https://arxiv.org/abs/1008.0031) are 6.1″, 6.5″ and 12″ in W1, W3 and W4. A bright source's center can be measured much more precisely than its width. The 0.052″ is an observed offset, **not** a 0.052″ resolution or error limit.

| Independent band fit | Reference | Controls | Target offset | Median control offset | 95th percentile |
|---|---|---:|---:|---:|---:|
| 12 μm | Gaia at 2010.21 | 34 | 0.052″ | 0.136″ | 0.287″ |
| 12 μm | 3.4 μm image | 58 | 0.073″ | 0.124″ | 0.279″ |
| 22 μm | 3.4 μm image | 11 | 0.152″ | 0.626″ | 1.906″ |

**12 μm.** Fitting the width too gives 0.056″ against Gaia. Restricting controls to half to twice the target signal-to-noise ratio gives 0.042″ with 25 controls. We approximated the observing epoch by the mean start time of 19 short WISE archive entries covering the target. These are metadata entries, potentially overlapping, rather than a reconstruction of the exact stack weights. With the same Gaia matches at the earliest and latest entries, the offset ranges from 0.035″ to 0.063″. The target's parallax is 0.0043″ and is omitted.

**22 μm.** No other qualifying source had a clean Gaia match. All 11 comparisons are much redder than Hestia-2 in W1 minus W4 (5.97–8.57 vs 3.38 mag). Their positions may differ physically across bands. The raw target offset from the W1 fit is 0.80″. Subtracting the field median reduces this to 0.15″, or 0.19″ if both widths vary. With only 11 controls the empirical 95th percentile is simply their maximum. This is weak evidence and should not be used to assign the 22 μm light to the star.

## Testing an offset source

Using [the prior audit's brightness estimates](prior.json), a point source supplying the entire excess would contribute about 87% of the 12 μm light or 96% of the 22 μm light. In each signal-to-noise matched comparison image we displaced that fraction of a fitted Gaussian in eight directions, leaving the real pixel residuals in place. We refit the images and compared the measured displacements with the 95th percentile for the unchanged matched controls.

| Offset of simulated excess | 12 μm cases inside 0.292″ | 22 μm cases inside 1.906″ |
|---|---:|---:|
| 0″ | 192 of 200 | 88 of 88 |
| 0.25″ | 143 of 200 | 84 of 88 |
| 0.5″ | 17 of 200 | 84 of 88 |
| 1.0″ | 0 of 200 | 78 of 88 |
| 1.75″ | 0 of 200 | 49 of 88 |

This disfavors a single dominant 12 μm source a full arcsecond away in 2010. A closer blend is much harder to detect. With only half the flux displaced by 0.5″, 122 of 200 W3 cases pass. These counts reuse each of 25 and 11 fields and cannot be converted into detection probabilities or confidence levels. This test was designed after seeing the measurements. It assumes a point source, constant background and a simple fitted image profile. Extended galaxies, multiple contaminants, color-dependent distortions, variable flux and catalog selection could alter the result.

[Initial fit plan](PLAN.md) · [Sensitivity plan](INJECTION.md) · [Fit summary](result.csv) · [All fits](fits.csv) · [Individual residuals](residuals.csv) · [Simulation results](injections.csv)

## Independent archive checks

Queries on 13 December 2026 used the coordinates in [the query log](queries.json). Empty coverage means no usable observation appeared in that search. It gives no upper bound on the source brightness.

* [ESA Gaia](https://gea.esac.esa.int/archive/) lists just this star within 36″. A very red or optically unresolved source could escape detection.
* [ESASky](https://sky.esa.int/) returned no overlapping JWST MIRI images or spectra and no Spitzer IRAC images. There were also no listed centers in those tables within 0.3°. A separate [MAST](https://mast.stsci.edu/) query counted zero JWST observation centers within the surrounding 0.5° box. A control box in Orion returned records.
* [Spitzer Enhanced Imaging Products](https://irsa.ipac.caltech.edu/data/SPITZER/Enhanced/SEIP/overview.html), including MIPS 24 μm, showed no overlapping image footprint, no image center within 1°, and no source-list entry within 60″. An Orion test point returned 136 image records. The legacy Spitzer Heritage Archive data endpoint returned HTTP 404. These checks cannot exclude an observation omitted from the enhanced products.
* The [IRSA](https://irsa.ipac.caltech.edu/) AKARI IRC catalog had no source within 60″. The broader archive search reported IRAS map products along with WISE, SPHEREx and 2MASS. None supplied a second subarcsecond 12 or 22 μm position here.

## One decisive observation for the simple alternatives

Obtain dithered **JWST/MIRI F1130W and F2100W** imaging, register the field to Gaia, and fit flux at both predicted locations allowing for any detectable stellar photosphere. Check exposure times and saturation in the exposure time calculator. The [published image widths](https://jwst-docs.stsci.edu/jwst-mid-infrared-instrument/miri-instrumentation/miri-filters-and-dispersers) are 0.390″ and 0.685″. The 1.70″ expected separation from the W3 model spans 4.4 and 2.5 such widths. Filters differ from WISE, and the 22 μm source need not be the same one.

| Hypothesis | Approximate J2027.0 right ascension | Declination |
|---|---:|---:|
| Excess moves with the star | 43.548389° | +5.882415° |
| All W3 excess comes from one fixed source | 43.548226° | +5.882860° |

Coordinates are ICRS predictions, rounded for planning. The stationary location comes from dividing the measured 2010 offset by the estimated excess fraction and adding it to the 2010 Gaia position. Its uncertainty is of order a few tenths of an arcsecond under the tested assumptions. Propagate Gaia to the actual observation date. Bright excess near the old position would support contamination. Excess tracking the star would favor a physical association. Flux in both places, a vanished signal, a different spectrum or poor registration could leave the result unresolved.

## Reproduction

In a working copy with Python, NumPy and SciPy, run the following commands. The injection script runs the centroid fits as well.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B inject.py
python3 -B projection.py
```

The compact pixel file contains 19 × 19 cutouts, subpixel centers and local sky-coordinate transforms for the 109 AllWISE rows. The fixed-width fits use 11 × 11 pixels for W1/W3 and 15 × 15 for W4, bounded within two pixels per axis of the catalog position. No fit reached that boundary. We subtract the median field offset on each axis, omitting each evaluated control from its own correction. The Gaia subset uses G < 19 and exactly one propagated match within 1″ with RUWE < 1.4. Comparison colors are unmatched. These exploratory checks have not been peer reviewed.

To regenerate the chart, run `python3 chart.py` with Matplotlib. To refresh full tiles and catalogs separately, copy the scripts, `queries.json`, `tiles.sha256` and `prior.json` into an empty directory. Run `python3 fetch.py` with Requests, then `python3 cut.py` with Astropy, then the two analysis scripts. The archive holdings and row order can change.

This work uses [unWISE](https://unwise.me/) coadds by Dustin Lang, AllWISE data from NASA/IPAC IRSA at Caltech, and Gaia DR3 from ESA and the Gaia Data Processing and Analysis Consortium. Prior identifications include [ULKER22](https://doi.org/10.5281/zenodo.24761297) and [Hestia](https://skydex.org/hestia-anomalous-ir-excess-k-dwarfs).
