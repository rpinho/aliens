# Imaging replay

The original pixel cutouts, reduced catalog rows and numerical controls are included. Run from this folder in a copy if preserving file checksums. Python 3.12, NumPy 2.5.5 and SciPy 1.18.1 were used.

```sh
python replay.py
# Optional visualization with matplotlib
python figure.py
```

The replay regenerates the centroid, morphology, asymmetry, injection and aperture calculations from stamps9.npz, stamps10.npz, sources and sample tables. It checks summary counts from nearby.csv. PHOTOZ and source selection use reduced tables offline. SHA256SUMS covers the packaged files. The reports have no publication status.

## Method and selection

* targets.csv lists the three DESI positions. Match the nearest Tractor source in each DR9 and DR10 southern brick. sources9.csv and sources10.csv give its three nearest neighbors, coordinates, shapes and observed fluxes in nanomaggies. East and north use the brick's 0.262″ pixel scale. FITBITS=8192 denotes iterative detection, 128 identifies Gaia. Comparing alternative profile χ² values for a Gaia-forced point source does not independently establish extension.
* stamps files contain original 31×31 coadd pixels per object, including controls, with the corresponding all-source model and inverse variance. FITS rows increase north and columns west. In each image subtract the median beyond 3.4″, masking nonpositive weights. Iterate Gaussian-weighted first moments from the catalog position 16 times, limiting each coordinate to ±1″. Weights are angular standard deviations. Primary color contrast is z minus g. Report all three widths. Subtract the median two-dimensional control shift, then take the length. Negative noisy pixels are retained. The centroid can be unstable for weak sources, especially at 7847. The shared exposures in DR9 and DR10 do not give independent replications.
* For 8012 and 8378 select other same-brick unmasked Gaia-linked PSF entries with positive grz flux and coverage, within a factor of four in r and at least 20 pixels from a brick edge. For 7847 drop the Gaia restriction because very few are that faint. For centroids require no catalog neighbor within 4″. Rank by absolute natural-log r flux ratio plus 0.7 times angular distance divided by 900 arcsec. Take 48. Controls are free of the 7847 target's specific halo flags. Differences in color, motion, background and point-spread function can remain. Exceedances are descriptive. The choices after inspecting the data are recorded in CHECKPOINT.md.
* contrast.csv gives opposing 0.38″ Gaussian aperture differences relative to the central one, around each band's 0.55″ center. Compare the mean of g, r, z with the maximum over 16 control directions. morphology.csv gives the ratio of 0.5″ to 1.4″ Gaussian-weighted flux at the fixed position, X denoting the median over bands. Injections add PSF-convolved catalog exponential profiles at the observed band flux ratios, using Gaussian coadd PSFs and no extra noise. This models color sensitivity and does not calibrate source-detection efficiency.
* For density controls nearby.csv includes all extended detections within 3″ in the full Gaia comparator pool, without isolation. The compatibility test uses the griz+WISE bounds in the 10.1 photo-z sweep, where available. frequency tables additionally summarize the nearest-object cut without the redshift requirement. The photo-zs are observationally distinct from the DESI spectra but share imaging with the centroid test.
* transfer.py integrates an exponential profile over a circular aperture convolved with the chosen seeing kernel. The continuum scale assumes flat fν and 3631 Jy per zero AB magnitude. Relative coupling is normalized to a centered point source. The zero-β row denotes a Gaussian. The shift parameter toward=0.3 moves the entire source inward as a sensitivity check. The fixed-center flux inputs 2.61228 and 3.06370 in units of 10⁻¹⁷ erg s⁻¹ cm⁻² come from the companion audit's line_stats.csv. The header information in seeing.csv is descriptive and does not enter the analysis.

## Reconstruction from public files

The [Legacy Surveys](https://www.legacysurvey.org/dr10/files/) DECam data were retrieved from [NERSC](https://portal.nersc.gov/cfs/cosmo/data/legacysurvey/). manifest.csv stores 69 original URLs and SHA-256 values. Data credit to the DESI Legacy Imaging Surveys and DECam. Additional dependencies for rebuilding from the public files are curl, fitsio 1.4.2 and Astropy. Allow several GB of free space.

```sh
python acquire.py 10 cat image model invvar
python acquire.py 9 cat image model invvar
python sweeps.py
python pack.py
python null.py
python replay.py
# Optional DESI header extraction from the companion study's original cframe files
python catalog_extra.py /path/to/DESI/raw
```

The 7847 brick has no i-band image, model or inverse variance. These are deliberately skipped in analysis. For independent checks see the original [catalog definitions](https://www.legacysurvey.org/dr10/catalogs/), [bit masks](https://www.legacysurvey.org/dr10/bitmasks/) and [source modeling description](https://www.legacysurvey.org/dr10/description/).
