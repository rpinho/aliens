# SPHEREx-only color consistency. Frozen before measuring D1 or D2 source stamps

Known prior work includes the D3–D6 shape, earlier optical, 2MASS and WISE colors, Gaia motion and the ability to fit the three longest detector ratios with unusually red, heavily extincted models when external constraints are dropped. No target D1–D2 measurement is known. This trial uses no optical color, Galactic dust map, distance or absolute luminosity in the fit. Gaia coordinates select stamps and reference stars.

## Data and eligibility

D1 and D2 footprint metadata from both public releases give 61 and 58 potential exposures. Use only the 30 D1 observations whose D4 partners and 29 D2 observations whose D5 partners were already selected in the broader study. Reuse its D3/D6, D4 and D5 measurements. Pair by release, observation ID and measured midpoint difference ≤1 second. Count each pair once. No assumption that all three pairs are simultaneous.

D1–D2 use exactly the previous 1.07° field, same Gaia reference IDs, stamp selection, masks and quality thresholds except wavelength windows [0.72,1.14] and [1.08,1.68] μm. Retain valid positive 5×5 aperture and free-center effective PSF fits with good pixels and peak ≥8 sigma. Require ≥8 pairs of each type, each covering ≥2 seasons of ≥3 pairs with median peak S/N ≥12 in each of the six bands. Consider field validation stars with previously defined Gaia BP−RP from 0.85 to 1.85. This optical cut is only on comparison stars. Do not use the target in calibration.

## Null models

Use the earlier 354 valid ATLAS9 photospheres from Castelli–Kurucz (CK04) with effective PSF measurements, and independent 87 smooth 2000–30000 K Planck continua with aperture sums. In each include **all** 210 combinations of G23 extinction curves R_V 2.3, 3.1, 4.0, 5.0, 5.6 and E(B−V) values 0–0.35 in 0.025 steps plus 0.4–3.0 in 0.1 steps. No prior extinction bound. Evaluate at each observed wavelength by interpolation. Calibrate directly in detector amplitude units, assuming common nominal pixel solid angle. Do not empirically adjust zero points.

For a trial model at each observation compute log(red/blue) observed minus predicted, for the simultaneous pairs D4/D1, D5/D2 and D6/D3. A common visit-dependent positive brightness factor cancels exactly. Within each pair type take the median log residual. Use the minimum over models of the maximum absolute value of these three medians. Exponentiate for a discrepancy factor ≥1. A model is compatible at factor ≤1.25. Report whether both methods reject the static continuum, and the best result when E(B−V) is limited to 0.35 as a secondary comparison. Also test each pair separately and each season with ≥3 pairs per type. A color that changes between different pairs or seasons can defeat the common-shape assumption.

## Gates

For each method require ≥30 controls and ≤5% observed incompatibilities. Draw 10,000 direct controls, sign-scrambled fitted residuals and distinct-pair means of residuals, with <5% flag rates each. Evaluate the latter two as conservative bounds by testing residuals at their generating template instead of minimizing again. Inject an additional smooth 800 K continuum with twice the stellar flux at 4.70 μm for a nominal 4500 K star, applying wavelength-specific multiplicative factors to **both** detectors at every measurement before refitting. Require ≥90% recovery on 10,000 empirical draws. This measures the specific signal scale proposed, not all forms of extra light.

Independently, for 3,000 simulated stars per case, generate colors at representative paired wavelengths (0.92,2.95), (1.34,4.10), (1.90,4.70) μm with 4% Gaussian log color scatter, photosphere temperatures 4000–5000 K and E(B−V) ≤0.35. Use an exact nearest-neighbor calculation in log-color space and compare with brute force. Require <5% null flags and ≥90% recovery of the same strong 800 K injection. Include weaker signals, other spectral shapes, and false positives from varying extinction between the three observations.

Do not use target D1/D2 stamps until checks are saved. Report only methods passing all gates. A failed alternate cannot be promoted. If neither passes, preserve failure without target evaluation. A disagreement between passing methods blocks a joint rejection. Verify on a fresh local git clone. No publication.
