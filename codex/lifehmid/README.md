# Hestia-2 looked too bright for one slow dust model

**At 11.19 hours after an infrared exposure, ZTF measured 2.29 times the largest g-band flux allowed by a particular slowly varying model.** This is a conditional test of a thermal continuum plus dust. It depends strongly on one infrared exposure. Relaxing the assumptions permits an ordinary varying source. No evidence for technology. Private.

## Scorecard

[SPHEREx](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/results.html) recorded a pair of near-simultaneous fluxes at 2.172 and 4.835 μm on MJD 61069.66197. An earlier analysis of Gaia DR3 5628404318169472 required a model-dependent optical change over the following 26.09 h. ASAS-SN missed both endpoints. The [ZTF archive](https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?POS=43.548375,5.88245&WHERE=obsjd%3E2460880) has exposures **between** them, on January 30 2026. They fall outside the earlier 2.5 h gate. This test propagates explicit limits on rates to each new observation. The earlier simultaneous spectrum test remains closed.

| Band | MJD UTC midpoint | Delay from infrared | Zero-point adjusted magnitude | Shift from nearby visits, PSF / aperture |
|---|---|---|---|---|
| g | 61070.128044 | 11.19 h | 14.350 | +0.007 / +0.002 mag |
| r | 61070.168090 | 12.15 h | 13.347 | −0.004 / −0.003 mag |

These are instrumental magnitudes plus the frame zero point before a color transformation. The model predicts those same quantities using [ZTF calibration equation 2](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_pipelines_deliverables.pdf), calculating simultaneous synthetic PS1 g and r at **each** measurement. The observed g and r exposures were 58 minutes apart. Their color is not assumed constant. Catalog magnitude errors are 0.008 mag. Frame zero-point RMS is 0.044 and 0.040 mag. The two imposed optical tolerances are stress tests, not confidence intervals.

### Direction and scale

For a fixed temperature and dust law, write log infrared flux = log normalization + log Planck shape − opacity × E(B−V). The 87 temperatures and five dust laws are the earlier study's finite grid. Let L bound the absolute change per day separately in natural-log normalization and E(B−V), in their respective units. L = 0.25 allows up to 0.11652 in either parameter in 11.19 h, including up to 12.4% normalization growth. This numerical cap is a testable example, not an established physical speed limit.

Require all 106 infrared fluxes from 53 paired observations within a factor of 1.25 using the prior aperture method. Among the 255 shapes that could fit those data without a speed limit, the first critical pair implies **g ≥ 15.249** at the ZTF time under L ≤ 0.25. Measured g = 14.350 is brighter. Even allowing measured g + 0.10, the flux exceeds the maximum by 2.09 times. Independent integration in flux units gives the same inequality to 0.00001 mag in sign.csv. This single-pair calculation uses the other 52 dates to filter allowed shapes. Starting instead with only that infrared pair, both optical bands and all 435 shapes also gives zero feasible shapes at L = 0.25.

### Assumptions that change the answer

The table brackets the smallest compatible L, with ±0.10 mag optical tolerance. Left endpoints come from a relaxed linear program. Right endpoints are feasible histories checked by direct integration. The same cap applies to both parameters. The two numerical units are weighted equally by choice.

| Infrared extraction | Allowed factor | Lower bound | Verified feasible |
|---|---:|---:|---:|
| Aperture | 1.25 | 0.535 | 0.567 |
| Profile weighted | 1.25 | 0.423 | 0.4535 |
| Aperture | 1.30 | 0.287 | 0.317 |
| Profile weighted | 1.30 | 0.176 | 0.205 |

The last case admits an ordinary slower history. With the default aperture inputs alone, the earlier lifeh2 study obtained a minimum of 0.196/day. Adding the two ZTF bands and using a wider ±0.25 mag still requires at least 0.492/day. Substituting direct ZTF response curves gives 0.540–0.572 at ±0.10. **Removing the single critical SPHEREx pair collapses the default bound to 0.117–0.122.** The answer is therefore sensitive to wavelength-dependent detector losses, shared absolute calibration, blends, ordinary non-Planck stellar spectra, emission lines, the law of extinction and changes between epochs. The upper and lower values above are rounded. See certificates.csv, results.csv and ablate.csv for exact values.

## What passed and what did not

* The original target association is 0.312″ and 0.342″ from propagated Gaia. Target peaks are 5.0% and 17.5% of the two saturation thresholds. Six comparison nights flank the Jan 30 frames. The 14 ZTF PSF catalogs supplied 145 valid control stars and 72 held out. Fourteen corresponding 0.4° science cutouts gave 28 full matches and 14 held out. No held-out shift exceeded 0.048 mag. Shift trials of ±0.8 mag recovered all 8,192 injected examples per filter and method, with zero false hits on originals or scrambled differences. These tests are in measured magnitudes and do not model a newly undetected source. They establish relative photometry at modest contrast. They cannot validate all absolute zero points or rule out an unresolved contaminant.
* All 43 feasible same-exposure comparison stars with matched g photometry pass the one-band upper-flux test. These ordinary colors usually permit a very wide range of bright models. A lack of false hits in 43 stars does not establish a 1% empirical error bound. Their ages, spectra and colors need not match the candidate. This was a post hoc test. No population significance is assigned.
* TESSCut and the independent Sky Patrol TESS index stop at sector 71 at the source. LCO found no public reduced exposures Jan 28–Feb 1. ESO and Euclid ObsCore queries returned empty tables for MJD 61068–61072. IRSA ObsCore returned SPHEREx and its products. MAST general searches timed out or rejected INTERSECTS, and an ancillary SIMBAD lookup failed. No general archive absence is inferred.
* The model does not assume g was flat throughout the 26 hours. Changes faster than the imposed cap can fit. An independent near-simultaneous observation of the 2.17 and 4.83 μm contrast with g, or recalibrating that SPHEREx exposure against like-color stars, could distinguish a problematic infrared pair from real rapid variation. The most important next test is the leverage exposure itself.

## Log and replay

PLAN.md, OPTICAL.md and RESPONSE.md fix the choices before the ZTF target measurements. SHORT.md, FIELD.md and SIGN.md specify separate challenges after seeing results. pass/ contains [SVO](https://svo2.cab.inta-csic.es/theory/fps/) PS1 and Palomar ZTF g and r throughputs. The synthetic optical linearization envelopes use 601 samples in E(B−V) from 0 to 3. A bound on the second derivative follows from the variance of the extinction coefficients under the band response, no greater than one quarter of their squared range times 2.5/ln(10). This bounds interpolation between samples. evaluate.py solves inner and outer programs. short.py checks 16 feasible paths and derives the independent monotonic single-pair flux bound. units.py recomputes the direction and scale in flux units and checks the counterexample. Inputs are inherited from ir_simultaneous and lifeh2 and include the [Gordon et al. 2023](https://doi.org/10.3847/1538-4357/accb59) curves, SPHEREx aperture and effective profile fluxes, and Gaia DR3. See files.json, longer.json, d6.json and opt.json for archive URLs and hashes.

Run sh replay.sh /absolute/path/to/private from this checkout with requirements.txt. Frozen survey responses and full image cutouts are in ../private. Catalogs are in ../private/opt. zimages.py retrieves each cutout sequentially after initial parallel transfers returned HTTP 503 and gzip compressed files. The gate was run again after all 14 arrived. ZTF data were obtained using the Samuel Oschin Telescope at Palomar and NASA/IPAC Infrared Science Archive. This work also uses ESA Gaia and DPAC, NASA SPHEREx, MAST, the LCO archive and ASAS-SN Sky Patrol V3.
