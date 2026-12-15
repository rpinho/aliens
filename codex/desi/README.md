# Independent DESI repeat-line audit

Start with [REPORT.md](REPORT.md). Read [PLAN.md](PLAN.md) and [CHECKPOINT.md](CHECKPOINT.md) for the order of exploratory choices. This directory is self-contained for the main spectral tests. Keep the original and rerun in a copy if comparing generated CSV files. Programs expect this directory as the working directory.

## Offline replay

Use Python with NumPy and SciPy. Tested with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1.

```sh
python replay.py
```

This verifies all nine primary exposure fits and all four combined fits, then regenerates companion fits, offsets, masks and trimmed/crossed controls. The compact inputs coadds.npz and epochs.npz contain real DESI flux, inverse variance, masks and banded resolution matrices from the public products used. The coadds also carry the exact wavelength grid and a stellar template before convolution. Arrays are indexed by HEALPix number or exposure ID followed by a camera and field suffix. No synthetic detections are included.

* targets.csv gives the candidate key, coordinates, redshift from the **stellar** fit and exposure metadata. visits.csv adds topocentric conversions and fiber positions. catalog.csv includes imaging metadata, fluxes in nanomaggies and fit labels.
* line_stats.csv reports the fixed-center linear and stellar-subtracted fits and the separately refined primary. control.csv gives sky and adjacent-fiber checks. alias.csv diagnoses the most conspicuous wrong-shift residuals at 8400 and 8416.8 Å.
* companions.csv includes the wider exploratory suite of line identifications at grid and refined centers. Code names O3/o3 mean [O III] 5008/4960, O2a/O2b mean [O II] 3727/3729, Ne3 denotes [Ne III] 3869. Fluxes are in 10⁻¹⁷ erg s⁻¹ cm⁻². The ratio column tests measured secondary minus predicted secondary under a fixed unresolved profile. Redshifted alternatives were inspected before defining the stack.
* stacks.csv, shifts.csv and shift_stats.csv give six-line scores and controls. The version called raw uses a stellar template and the refined primary at default ±20 Å. The version called linear skips the template. coverage.csv and split_clean.csv explicitly omit the two masked visit cores. The column zero_masked is the score in the report. robust.csv applies the core requirement to offsets and checks the trimmed statistic too. xcheck.csv cross-assigns hypotheses to other objects.
* halo.csv gives all and clean counts in dark HEALPix 9048. Clean means TGT, COADD_FIBERSTATUS=0 and ZWARN=0. halo_controls.csv lists nearby clean targets under 1.5 nanomaggies in g within 1200 arcsec with at least 700 good blue pixels. Filter match=1, exclude the study target and correlate dist with blue by exposure for the reported comparison. halo_subtract.csv contains a median of these matched neighbors subtracted after local scaling. Sum the six non-Ha after values per exposure and divide by √6 for its secondary score.
* same_fiber.csv records the auxiliary original-pipeline matched-filter scores at the exact primary pixel on other targets. This test depends on the initial investigator's full, unarchived forced.npz cache. The included table can be summarized directly. The original public peak tables do not suffice to rebuild this particular control. It does not enter the compact replay.

## Full provenance and optional reconstruction

Source candidate tables are in the [release](https://github.com/rpinho/desi-laser-line-search-2026) and [Zenodo version](https://doi.org/10.5281/zenodo.25151007). Public [DR1 iron products](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/) and the [DR1 software list](https://data.desi.lbl.gov/doc/releases/dr1/software-version/) specify the survey data and [stellar templates](https://github.com/desihub/redrock-templates/tree/0.8). raw_manifest.csv contains the exact SHA-256 hashes for full FITS files and byte ranges used for partial coadd reads. For each entry the extent starts at byte_offset and is bytes long. The downloads require curl, HTTP Range support for coadds, several GB free in the parent directory and Astropy. Tested with Astropy 8.0.3. astropy-healpix is only needed when regenerating targets.csv from the release.

```sh
# Optional input selection
python identify.py /path/to/desi-laser-line-search-2026
# Rebuild public inputs in ../raw
python get.py redrock cframe sky
python templates.py
python slices.py
python field.py
python red.py
python raw_manifest.py
# Extract and regenerate the field and candidate products
python extract.py
python compress.py
python fit.py
python epochs.py
python beta.py
python subtract.py
python replay.py
# Optional with the full original pipeline cache and pandas plus pyarrow
python repeat_fiber.py /path/to/full-investigator-run
```

SHA256SUMS covers the packaged files before reruns. Different array archive serialization, floating point conventions and CSV formatting can affect checksums after regeneration. This audit is independent code applied to the same survey observations. New observations are needed for physical confirmation.
