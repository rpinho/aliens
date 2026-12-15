# VISIR B10.7 private archive

Program 114.276B.002, J025411.56+055258.2, 22 October 2024 UT. The ESO raw inventory gives 9.97–11.31 μm. There is no direct 3–5 μm measurement or astrophysical detection in this check.

## Archive scorecard

- 56 of 56 science files, 331,070,609 compressed bytes, 04:27:07–05:24:55 frame starts, 14 complete ABBA cycles. Six of six matching CALIB STD files, 35,733,312 compressed bytes, three AB pairs. The [ESO observation TAP](https://archive.eso.org/tap_obs/sync) query in query.txt covers the 24 hours from 21 October noon UTC. It returned 138 VISIR rows. The target list from the preliminary inventory matches that query exactly by identifier.
- All 62 unique files in ../raw have compressed and expanded SHA256 recorded separately in manifest.csv and standard.csv. Astropy verifies file structure and both FITS CHECKSUM and DATASUM for all 248 HDUs. All 186 floating point images are 512 rows × 1024 columns with >99% finite values. Headers match date, target, filter, observing type, program and template sequence. A second implementation parses FITS records and end-around carry checksums directly. It passed all 248 HDUs, rejected 4,960 seeded single-bit corruptions across independently sampled blocks, and accepted all restorations. Both paths share gzip. Checksums test byte integrity, not absolute calibration, source identity or cryptographic provenance.
- Same-night standard candidates appear below. Fluxes are ESO catalog models, **not measured photometry**. The HD name after removing leading zeros and the nearest entry to the telescope J2000 target agree for all six, with separations ≤0.012″. These are metadata coordinates. The nod-offset pointing coordinates are unsuitable for a direct tight catalog match. The three imaging extensions have zero CD matrices in every file. Absolute astrometry requires another calibration.

| HD | Pair starts UTC | Airmass at starts | Model B10.7 Jy | Use |
|---|---|---|---|---|
| 9692 | 22 Oct 04:12, 04:14 | 1.002 | 4.26994 | Immediately before |
| 12524 | 22 Oct 05:32, 05:33 | 1.083–1.084 | 10.00419 | Immediately after |
| 188603 | 21 Oct 23:35, 23:36 | 1.028–1.029 | 12.15258 | Earlier consistency check |

## Calibration limits

All are VISIR IMAGE,CHOPNOD perpendicular, pixel scale 0.0453″, no jitter, DIT 0.0066 s, NDIT 15. PFOV is text in the raw FITS and is converted to a number for the regression test. The header EXPTIME matches a single DIT. Detector sequence durations are 56.9316 s science vs 75.9924 s standards. Science uses 8″ throw and 227 chop cycles per file vs 13″ and 303 cycles for standards. Confirm the pipeline normalization and accepted cycles before transferring fluxes. The science airmass 1.162–1.213 lies above every standard. Throughput at target airmass needs extrapolation. Time, atmospheric absorption, seeing, detector response, color, aperture losses and beam geometry can confound such a transfer.

The [ESO manual §9.1](https://ftp.eso.org/pub/dfs/pipelines/instruments/visir/visir-pipeline-manual-1.11.pdf#page=39) describes visir_img_reduce. Process science pairs as IM_OBS_CHO_NOD_JIT. Separately use standard pairs IM_CAL_PHOT with IMG_STD_CATALOG, compare conversion factors, inspect all beams, residual backgrounds and any detector nonlinearity before trusting a flux scale. The manual cautions against low-count linearity correction. [Section 7.1](https://ftp.eso.org/pub/dfs/pipelines/instruments/visir/visir-pipeline-manual-1.11.pdf#page=34) defines the model units. The public [ESO VISIR kit](https://ftp.eso.org/pub/dfs/pipelines/instruments/visir/visir-kit-4.6.5-6.tar.gz) matched the [published cksum](https://ftp.eso.org/pub/dfs/pipelines/instruments/visir/visir-kit-4.6.5-6.tar.gz.cksum). Only static FITS files read, no kit code executed.

../static/ima_std_star_cat.fits contains 426 stars. ../static/visir_bpm.fits extension BPM_AQU_IMG flags 1,578 pixels over 1024². The one-based detector window beginning at (1,257) suggests mask[256:768,:] with 325 flagged pixels, contingent on detector orientation and proper registration. Validate that crop against residuals before relying on it. No science reduction performed.

## Replay

In a sibling clean clone run `sh replay.sh` with ../raw and ../static present. To rebuild those caches from the pinned metadata use `sh fetch.sh`. The latter rewrites manifests and fails the git comparison on any difference. inventory.py refreshes the night query separately. Tested with gzip, cksum, Python 3.15.2 in ../env, Astropy 8.0.3, numpy 2.5.5 and requests 2.34.2. No publication or third party communication.
