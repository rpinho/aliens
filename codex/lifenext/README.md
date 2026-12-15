# Did two ground telescopes catch the TESS dip in Tabby's Star?

**The direct images are suggestive. The predeclared test failed.** In Texas, the star faded between two visits. In Tenerife later that day, it brightened between two visits. All four changes in g′ and r′ had the same sign as the TESS changes. At each radius, at least one comparison star showed the same sign pattern. At most 29% of the baseline injections cleared the original detection threshold. We cannot infer a planet, achromaticity, recurrence or anything technological.

### What is independent?

[Madurga-Favieres et al. 2026](https://doi.org/10.1093/mnras/stag1273), Tables 1 and 4 and §3.3.1, gave the predictions, the approximate shape and the TESS interpretation. The star is KIC 8462852, TIC 185336364. The historical test fixes BJD TDB 2458730.164, duration 21 h and depth 1.1%. The paper mentions an LCO TFN/OGG archival search and separate 2025 follow-up. This re-reduction measures [LCO](https://archive-api.lco.global/frames/) ELP/TFN NOAO2019B-010 images contemporaneous with TESS on 2019 September 3. No claim to be the first to use these images. This is independent instrumentation at a known event. The data do not represent a second transit.

The local Git sequence is PLAN (d6bf342), COLOR (3497d2a), HARMONIZE (320f2fc), BLOCK (13b92b7), CCD (c8566b9). The first four preceded the corresponding photometry. The last was explicitly exploratory after a partial catalog pass. Subsequent code and checks are included here. No external registration or release.

### October 2026 recurrence

The proposed most probable period spans 1301.0–1303.6 d. One public LCO sq46 sequence intersects the paper's 2461332.2–2461337.3 BJD window. Six B and six i′ frames on Oct 20 span about 27 minutes. The maximum geometric overlap is under 18% assuming uniformly tested 21-hour event centers across those 5.1 days. This geometric fraction has no posterior interpretation. A single B exposure Sep 27 and no i′ comparison nights fail the three-night baseline requirement. We did not look for an October dip. A MAST search found no relevant TESS series. A 1.98″ ZTF query returned column headings only. AAVSO was inaccessible in this check and an ASAS-SN endpoint returned 404. This leaves coverage unresolved elsewhere. Kepler cannot cover either 2019 or 2026 and was not used after the time-window check failed. Upcoming windows 4 and 5 in Table 1 require new observations and independent verification of the ephemeris before use.

### Primary historical test

140 full images, Sep 1–6, plus 202 range-fetched baseline catalogs, Aug 19–Sep 18. We retained the first/last per extra group and excluded 18 WCS failures. The resulting 324 frames each have columns for 324 candidate field positions from Gaia DR3. There are 40 frames inside the ±0.60 d exclusion from baseline training. Of these 32 cover the four Sep 3 visits, 24 inside the ideal trapezoid. The other eight on Sep 4 are neither baseline training nor part of Sep 3. Frame times include exposure midpoints, site positions and barycentric corrections. All 32 Sep 3 positions agree within 0.19″ with the propagated target. No bad core pixels, peaks at most 39% of saturation.

[BANZAI catalog definitions](https://lco.global/documentation/data/sep-catalog-headers/) and the [TESS product](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2019226182529-s0015-0000000185336364-0151-s_lc.fits). In block.csv methods 0/1/2 mean 6″ diameter/Kron/5″ diameter. Linear models remove airmass and FWHM, flat models remove the median, all after ensemble calibration on out-of-transit images. Local is a sensitivity recentering within three days after calibration. Off-event windows are nearest in clock time within a camera and UTC date, sometimes reusing one group twice. Each g′,r′ pair is weighted equally. Regressing on TESS quality-zero median measurements within ±0.012 d gives the following.

| Method | Scale vs PDCSAP | Baseline date pairs at least as high | Non-reference stars at least as high | Injection recovery |
|---|---:|---:|---:|---:|
| 6″ linear | 2.857 | 5/231 | 28/55 | 4.86% |
| Kron linear | 1.336 | 59/242 | 49/55 | 28.49% |
| 5″ linear | 4.063 | 5/231 | 16/55 | 4.52% |

The TESS templates are actual locally normalized PDCSAP and SAP, without forcing their peaks to 1.1%. The third template, shape, is exactly a 1.1% trapezoid. Its corresponding recoveries were 4.86%, 29.00% and 4.52%. The Kron TESS-corrected g′−r′ excess was −0.289 percentage points with a nominal 95% control range −1.17 to +3.06. Both telescope-specific intervals include zero. A 30% deeper blue injected shape was rarely recovered. The 90% required power failed by a large margin. No robust color inference.

block.py draws 4,096 calibration and 4,096 test date pairs with replacement, then adds the template in residual space. This tests sensitivity conditional on the baseline. These draws reuse a small pool of distinct nights. splits.py independently recomputes the scales and splits UTC dates before drawing 512 controls per split for 98–99 valid splits out of 100, with multiplicative signal injection. Reference and detrending coefficients still use all off-event dates. Held-out false triggers were 5.64%/3.73%/5.56%, above 1%. Kron accepted true injected ordering 26.64% and reversed ordering 24.18%. The score alone cannot reliably tell the difference.

### Exploratory CCD changes

Large apertures, 14–20 pixel sky annulus, target excluded from the reference set and within-camera visit differences. Positive indicates dimming. Units are 100 × change in −log flux, compared to percentage-point changes in TESS fractional depth, equivalent to first order.

| Camera | Band | TESS | 7 pixels | 10 pixels |
|---|---|---:|---:|---:|
| McDonald kb55 | g′ | +0.459 | +0.113 | +0.605 |
| McDonald kb55 | r′ | +0.428 | +0.221 | +0.424 |
| Tenerife kb81 | g′ | −0.438 | −0.413 | −0.332 |
| Tenerife kb81 | r′ | −0.337 | −0.700 | −0.542 |

challenge.py separately withholds each eligible comparison while always excluding the target, requiring complete images in all four combinations. None of 23 comparison stars matched the four changes as closely by RMS at either aperture. Two matched all signs at 7 pixels and one at 10. Those were different stars. Only the target matched at both. Only four comparisons are within 1 mag and 0.5 in Gaia BP−RP. Just six are outside every original reference set with complete data. Apertures and colors share errors. Selection after the primary analysis, different colors and brightness, and few independent tests make this ranking descriptive. The sky and Poisson/read-noise estimates in diag.csv omit scintillation, reference systematics and crowding. No raw pixel injection claim. Best next test is matched ground photometry from independent sites covering ingress, center, egress and multiple adjacent reference nights at a predicted repeat.

### Offline replay

Python 3.13 with requirements.txt. Run `sh replay.sh` from this directory for the compact archive. Run `sh replay.sh /absolute/path/to/work/lifenext/data` to rebuild the compact archive from the original 1.2 GB sibling data cache including the 140 CCDs, 202 range extractions and TESS FITS. Both check SHA256SUMS, including CSV tables and compact arrays. Floating-point byte identity is tested against the original environment. Histograms and diagnostics are in block.csv, challenge.txt, splits.txt, diag.csv, joint.csv, pixel_changes.csv, pixel_groups.csv, groups*.csv, times.txt and pack.txt. The reference environment is work/ir_late/env.

For a fresh download use a separate copy, install requests, create ../data and ../cache, and run coverage.py, lcoall.py, elp.py, download.py, historical.py, dates.py, gethist.py, rangefetch.py, gaia.py and gettess.py in that order. Public archive updates can change query results. Local frames use numeric archive IDs in hist_dl.json, ranges.json and dl.json. The latter are unused October and September 2026 data. Preserve original manifests for comparison. Live metadata and temporary URLs in sibling cache files stay private.
