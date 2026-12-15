# Can an ordinary reddened star explain Hestia-2?

**The tested reddened single stars miss the infrared rise when required to match the historical optical and near-infrared colors.** In a separate numerical check, 889 of 74,340 atmosphere/extinction combinations can match the three SPHEREx ratios alone within a factor of 1.25. Every one needs E(B−V) ≥0.70 mag and misses Gaia BP−RP or 2MASS J−Ks by at least 0.717 mag. The result relies on those anchors being relevant to the later infrared state.

## Measurements and scope

Gaia DR3 5628404318169472 has BP−RP 1.354. Its single quality-passing 2MASS match is 02541155+0552593, 0.207″ from the predicted 2000 coordinate, with J=11.762, H=11.143, Ks=10.971 and J−Ks=0.791. [IRSA's Galactic dust service](https://irsa.ipac.caltech.edu/applications/DUST/docs/background.html) gives E(B−V) 0.208 or 0.241 mag under two calibrations of the full sight line. That provides a foreground scale. A sky map can miss compact material and is not a hard upper limit. The primary grid extends to 0.35 mag. [Gordon et al. 2023](https://doi.org/10.3847/1538-4357/accb59) curves span R_V=2.3–5.6.

We use the 106 previously measured 2025–2026 SPHEREx D3–D6 points. At each exposure wavelength we divide both data and models by Bν(4500 K), take per-detector medians and divide by D3. The earlier broad report additionally divided the data by peer ratios. Here we compare directly with calculated stellar spectra. D5 samples around 4.05 μm and D6 around 4.70 μm, relative to D3 around 1.89 μm. D4 is a consistency check.

| Method and assumptions | Matching models | Observed D5/D3 divided by stellar maximum | Observed D6/D3 divided by stellar maximum |
|---|---:|---:|---:|
| ATLAS9, effective PSF, both anchors ±0.25 mag | 4,008 | 1.861 | 2.324 |
| Smooth Planck continuum, aperture, same anchors | 661 | 1.536 | 1.807 |
| ATLAS9, both anchors, E(B−V) extended to 3 | 6,564 | 1.392 | 1.661 |
| Smooth continuum, both anchors, E(B−V) extended to 3 | 1,104 | 1.410 | 1.663 |

We gave each ratio its own reddest model. The frozen rule requires both quotients >1.25. Both model families pass. Removing J−Ks alone leaves the primary quotients unchanged. The secondary calculation used native response samples, independent quadrature and direct interpolation of the stellar flux per wavelength. It retained 4,014 models instead of 4,008 and reproduced the primary two quotients within 0.000001. Even ±0.50 mag anchor tolerances leave no one spectrum within factor 1.25 in all three bands. These are finite-grid statements, not confidence intervals.

## What can mimic the rise?

- **The infrared shape alone is ambiguous.** Removing both anchors admits sufficiently reddened stellar fits under the expanded grid. Unanchored smooth cool continua can fit even in the primary extinction range. In the illustrative mixed-continuum study, 15 of 30 template/strength pairs admitted a fit with at least one anchor-matched star. We held the historical anchors fixed when adding light. This is an existence check, not evidence for a specific component.
- **An ordinary unresolved dwarf pair is a weak separate test.** The matched AllWISE source J025411.56+055258.2 is 0.058″ from the predicted position. W2=10.276±0.021 yields Ks−W2=0.695 mag. At absolute Ks=4.146, the reddest compatible single or pair among 64 empirical dwarf types and 2,080 pairs, allowing ±0.60 mag and the foreground grid, reaches 0.314 mag. This clears the extra 0.30 mag margin by only 0.081 mag. Intrinsic scatter, interpolation, noncontemporaneous photometry or variability could erase that margin. This test does not cover every companion or unrelated source.
- **Cross-epoch variability matters.** A common, stable star and screen is an assumption. A varying screen or different source mixture between Gaia, 2MASS, AllWISE and SPHEREx could defeat it. Depressing D3 alone by 60% triggered every injected control. For a 30% depression neither method triggered. The earlier simultaneous D3/D6 comparison reduces concern over a purely achromatic change between SPHEREx visits.

## Validation and limits

Of 96 comparison stars, 94 had a qualifying 2MASS anchor and all 94 admitted both families. The archival binary test covered 85. Neither test flagged a real control. Each returned zero flags on 10,000 direct draws, sign scrambles and distinct pairs per model. Both recovered all strong 800 K template injections at an extra-to-stellar ratio of two at 4.70 μm. At ratio one the recovery was 95.85% for ATLAS9/PSF and 4.04% for smooth/aperture. Neither recovered ratio 0.5. The archival test recovered all 10,000 added 1.25 mag shifts. Reusing a finite sample does not create 10,000 independent stars.

The two model families share optical data and extinction laws. The grids omit unusual atmospheres, arbitrary reddening laws and time-dependent SEDs. Spectra are sampled at the archive wavelengths without integrating individual detector line profiles. Different detector throughput errors, varying backgrounds and color calibration can distort the ratios. No assumption about physical association, chemical composition or technology is warranted. See PLAN.md, SOURCES.md, holdout_single.csv, secondary.csv, holdout_binary.csv and the two gate tables.

## Reproduce privately

Run `PY=/absolute/path/to/python ./replay.sh` with Python 3.13.17 and requirements.txt. The script verifies fixed input hashes and uses only bundled files. The optional extinction.py rebuilds the law table with dust_extinction 1.7. The local plan was frozen at ba6e2fb, stellar and binary code at c3e8c33 and e243329, field checks at a94d062, and target model fits at 2ec6211. audit.py is explicitly a secondary check.
