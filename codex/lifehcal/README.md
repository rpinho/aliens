# How much would the infrared color need to change?

Hestia-2, private calibration stress test. With the stricter infrared tolerance a shared relative D3/D6 correction of **+14.23% for aperture photometry or +18.70% for profile photometry** admits a slow history. These are sufficient changes to the measured ratio. The detector bias remains unknown. They are additional to the existing per-band tolerances. Split equally in log units, the aperture example raises D3 by 6.88% and lowers D6 by 6.43%.

## Scorecard

Reuses 55 pairs of [SPHEREx](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/results.html) fluxes from lifehrep d332f52b, including three observations over 4.3 min centered on MJD 61069.66197, and two [ZTF](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_pipelines_deliverables.pdf) optical fluxes from lifehmid b2d1ed51. Fits a thermal shape times [Gordon et al. extinction](https://doi.org/10.3847/1538-4357/accb59) at 87 temperatures and 5 dust laws. L caps change in E(B−V) and natural-log normalization separately per day. Equal numerical weighting and L=0.25 are illustrative. The optical tolerance is ±0.10 mag within each exposure. Measured g = 14.350 exceeded the flux allowed by the original single critical frame at the stricter aperture tolerance (g ≥ 15.249 after shape filtering). The expanded sample has two additional frames with the same problem.

Minimum multiplier of measured D3/D6 when applied in equal and opposite log increments to the three exposures. Each interval starts at a necessary lower bound, ending at a directly verified feasible gain. These are numerical brackets, not confidence intervals.

| Extraction | Per-band factor | L = 0.25 | L = 0.5 |
|---|---|---|---|
| Aperture | 1.25 | 1.13065–1.14223 | 1.03710–1.04826 |
| Profile | 1.25 | 1.17444–1.18700 | 1.07120–1.08344 |
| Aperture | 1.30 | 1.03868–1.04936 | 1 |
| Profile | 1.30 | 1.07838–1.09009 | 1 |

Applying the correction to all 16 D3/D6 pairs or only lowering D6 for the three exposures gives the same bounds to five decimals. Raising D3 alone differs for profile 1.25, L=0.25 (1.17740–1.18675). A D6-only correction divides its measured flux by the multiplier. The optical response in the linear program has conservative outer bounds across the extinction interval. certificate.py independently integrates the two passbands at each actual observation time, checks all 32 feasible histories against all 110 fluxes and the time limits, and bounds the gain below by propagating just the infrared color and D3 limit to g. With the stricter tolerance and L=0.25 even this relaxed calculation requires ≥10.68% and ≥11.13% split corrections.

## Differential controls and weaknesses

Measured changes in D3/D6 from frame 2 to 4 after dividing by a 4500 K reference at each wavelength were −2.39% and +4.66% for the candidate. Among 121 held-out stars after centering on 122 others, median absolute deviations were 7.14% and 6.05%, with 90th percentiles 21.56% and 14.00%. Both methods had poor power for a 14% change. In 8,192 resamples, using a log threshold halfway between no change and a 14% increase, false triggers were 19.5% and 16.6%, recovery 66.0% and 67.6%. Scrambled pairs did worse. Samples reuse stars. Even perfect sensitivity to changes between images would **miss a common bias**. No claim of measured bias or exclusion. Thermal atmospheres, wavelength-dependent structure, blends and faster histories remain possible.

Next falsifier is a cross-survey absolute color comparison to bright, isolated neighboring stars. It must control spectral shape and historical variability before a several-percent effect can be interpreted. Run sh replay.sh with requirements.txt. Inputs are reduced products copied from the two private studies above. Their raw replay records include archive queries, cutout verification and [SVO filter profiles](https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=PAN-STARRS/PS1.g). No new held-out exposures.
