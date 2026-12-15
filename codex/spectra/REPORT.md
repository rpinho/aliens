# A second telescope sees the northern excess near 8378 Å

**The light is independently visible. Its spectrum remains unconfirmed.** The VLT Survey Telescope's OmegaCAM camera shows a northward excess in this field in 2014, 2015 and 2018. The effect is strongest in the two i-band images and in r. No independent spectrum of the pair surfaced in the archives checked. The observations support a blend, without establishing that the neighbor produces the DESI line or has redshift 0.673.

![Directional light difference in KiDS imaging](directions.png)

## A prediction before inspecting the new pixels

[Legacy Surveys DR10](https://www.legacysurvey.org/dr10/files/) models a point source at 225.88119481°, +0.13643172° and an extended source at 225.88124592°, +0.13677893°. The latter lies 0.184″ east and 1.250″ north, position angle 8.4° east of north. Before looking at the new images we specified this direction, r as the primary band, and a 0.38″ Gaussian-weighted aperture in PLAN.md.

We retrieved the original [KiDS DR5](https://kids.strw.leidenuniv.nl/DR5/access.php) OmegaCAM coadds from ESO. For each image we subtracted light measured on the opposite side of the core at the same radius, then divided the difference by the central weighted flux. This dimensionless contrast is not the companion's fraction of total light. We repeated this in 36 directions for every control. A control counts as an exceedance if *any* direction reaches the target's contrast at the predicted direction.

| Band and coadd start | FWHM | Northern excess | Largest rotated control | Controls reaching it |
|---|---:|---:|---:|---:|
| r, July 2014 | 0.69″ | 8.47% | 2.66% | 0/28 |
| i, March 2014 | 0.69″ | 13.24% | 3.25% | 0/28 |
| i, August 2018 | 1.08″ | 12.64% | 4.91% | 0/28 |
| g, July 2015 | 0.83″ | 5.86% | 9.19% | 3/28 |

At r the strongest direction is 10° from the prediction. Varying the centering and aperture widths moves r contrast between 7.3% and 9.4%, with no exceedance in any variant. The two i images peak at the prediction or one angular step away. In u the candidate contrast is negative and all rotated controls exceed it. Several u-band control centroids are unstable. No useful u-band constraint follows.

The 28 comparison objects are nearby Gaia-linked DECam point sources within a factor of four in r flux and with no catalog neighbor inside 4″. The tests use a common set of controls, compare a preselected blend with isolated objects, and share the source selection with the first study. They measure how unusual the asymmetry is for isolated stars in these frames. They do not calibrate the probability of an unrelated superposition.

**Additional check after seeing the measurements.** Subtracting an empirical point-source profile from the other stars and searching 0.7–1.9″ from the center yields peaks at 0.3–0.4″ east and 0.9–1.1″ north in r, g and both i images. These peaks are 0.19–0.41″ from the proposed galaxy center. They can be biased by the bright core and the subtraction. No rotated control annulus maximum matches the r or i residual peaks.

The KiDS catalog itself lists a **single blended entry** at this pair, KiDSDR5 J150331.494+000811.38. Its photometric redshift of 0.23 describes a mixed aperture and cannot be assigned to the northern light alone. The other two KiDS detections within the 7.2″ query are south and west. The independent signature is the asymmetry in the pixels.

## Spectrum and duplicate check

We searched within 3″ of either model coordinate, using wider comparison fields where available. This catches the known pair even if one archive centers a spectrum on the other object. We recomputed distances from coordinates, including actual fiber positions when available.

* [DESI DR1 and EDR](https://data.desi.lbl.gov/doc/releases/). The full 60″ cone is in nested nside 64 HEALPix 31402. Of 30 enumerated program and reduction paths for this pixel, three returned Redrock FITS files. Other URLs returned HTTP 404 and were not treated as measured non-detections. The three DR1 main survey files contain 7,091 exposure rows. Only exposures **124035 and 124142** are inside the match radius. Both are the original TARGETID 39627794556128565 on fiber 4867. Bright and backup fiber positions are at least 19.50″ from the pair.
* [SDSS SkyServer](https://sdss.org/dr19/data_access/). DR17, DR18 and DR19 SpecObjAll are empty in the central ±36″ box. DR18 and DR19 have the same 17 spectrum IDs in a ±0.1° box. The nearest is 97.10″ away. DR19 AllSpec and spAll checks, including direct fiber-position queries, yield no closer match.
* [Gaia Archive](https://gea.esac.esa.int/archive/). The sole DR3 source inside 3″ has neither XP nor RVS data flags. The LAMOST DR9 external low-resolution catalog returns 36 observations in a 0.1° radius, the closest 47.18″ away. The medium-resolution query returned no rows.
* [ESO](https://archive.eso.org/). The ObsCore spectral and cube footprint query within 36″ returns no rows. A wider product-type check in the inner 10.8″ returns images only, providing the independent KiDS data. Archive indexing, releases, missing footprints and unsearched surveys limit this conclusion.

There is consequently no new spectrum on which to check the 8378 Å wavelength. The most direct next measurement remains spatially resolved spectroscopy along the pair, comparing the 8378 Å line and predicted [O III] 8298, Hβ 8135 and [O II] 6235/6240 features at the point source and the northern light separately.
