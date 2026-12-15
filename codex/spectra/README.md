# Independent 8378 Å archive and imaging check

Start with REPORT.md. Run the following commands inside a copy of this folder. The numerical replay needs NumPy and SciPy, and the optional plot needs Matplotlib.

```sh
python replay.py
python plot.py
```

The replay checks duplicate survey IDs, both target coordinates, original exposures and directional contrasts. It regenerates registry.csv, known.csv, directions.csv, checks.csv, residual.csv and residual_controls.csv.

* queries/ contains the original catalog responses. manifest.csv supplies exact URLs, byte counts and SHA-256 hashes of the inputs, including the KiDS cutouts, DECam Tractor table and DESI Redrock files. programs.csv includes the tested HEALPix filenames and HTTP statuses. The DESI position cache retains target and exposure IDs and coordinates. The SDSS proximity-function distance columns were ignored and angular separations recomputed from RA/Dec. SDSS cross-checks share data and cannot be summed.
* kids_stamps.npz retains unmodified 41 × 41 pixel squares (0.2″/pixel) from five KiDS stacks. Each band key indexes the candidate first and then the same 28 controls in sample.csv. Corresponding xy keys give WCS offsets from the rounded pixel coordinates in x and y. epochs.csv records the stack dates, widths and projected offsets. The DECam source positions determine where to look. The OmegaCAM pixels are independent of the DESI and DECam observations.
* For controls require REF_ID positive, TYPE PSF, MASKBITS zero, r flux within a factor four, nearest catalog neighbor beyond 4″ and a 24-pixel edge margin on every cutout. Subtract the median background beyond 3.3″ and center on each core using a 0.30″ Gaussian weight, iterating 18 times with a ±0.6″ guard on each coordinate. Measure the opposite-aperture statistic at the specified vector and rotations spaced every 10°. Alternate centering widths are 0.25″ and 0.45″. Alternate aperture widths are 0.28″ and 0.50″. These are Gaussian standard deviations, not aperture radii.
* The auxiliary residual calculation interpolates at 0.1″, normalizes by the weighted core, and estimates a median stellar profile per band, omitting the candidate and the tested control. Fit its amplitude, first derivatives and a constant background using only the core inside 0.55″ and the region outside 2.2″. Smooth the residual with a 0.25″ Gaussian and find its peak in the stated annulus. The normalization for this secondary test differs from the primary directional statistic.
* For a fresh retrieval in an empty working copy use Python 3, Astropy, SciPy, NumPy and curl. Run refresh.py, cache.py, extract_kids.py, then replay.py. Inspect any changed hashes. The optional programs.py re-enumerates public DESI directory entries and rewrites programs.csv. Dynamic catalog services can change output ordering or headers. The supplied offline replay uses the frozen inputs. SHA256SUMS covers the package before any regeneration.

Data from the Kilo-Degree Survey via the ESO Science Archive, DESI, Legacy Surveys, SDSS, ESA/Gaia/DPAC and LAMOST. The check used [KiDS DR5 product definitions](https://kids.strw.leidenuniv.nl/DR5/format.php), [DR19 data access](https://sdss.org/dr19/data_access/) and [DESI release documentation](https://data.desi.lbl.gov/doc/releases/). The archives searched are not exhaustive.
