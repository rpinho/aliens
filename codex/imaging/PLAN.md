# Plan before measuring images

Targets are exactly the three red features in the spectral study. Start from DESI DR9 reference coordinates. Use Legacy Survey southern DECam coadds and compare the corresponding model and residuals. Tests are exploratory. Gaia-constrained positions in the Tractor catalogs are not independent astrometry.

1. Match to DR10 and check for distinct catalog detections within 2 arcsec, flags, fitted morphology and extension statistic. Distinguish measured source morphology from a separate second component.
2. Primary contrast is g versus z. Fit band centers independently. Measure offsets relative to matched point-source controls over the same brick. Check r and any available i. Compare model centroids for bias by neighbors. Test sensitivity to fit aperture and synthetic offset components. Do not claim separation from color gradients alone.
3. Examine residual asymmetry, surrounding light and empirical point-source behavior. If available compare with DR9 as a consistency check. The releases share data. Treat the faint extended 7847 target in the bright stellar halo separately.
