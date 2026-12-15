## Input sources and optional reconstruction

All queries were run on 13 December 2026. Work in a fresh directory. The included analysis needs only NumPy and SciPy, plus Matplotlib to regenerate the chart. The following retrievals are optional. Preserve the input hashes if fetching a new version.

**TESS.** [MAST TESS-SPOC](https://archive.stsci.edu/hlsp/tess-spoc) from Caldwell et al. [DOI 10.17909/t9-wpz1-8s54](https://doi.org/10.17909/t9-wpz1-8s54). Files came from MAST at STScI. Funding for the TESS mission is provided by the NASA Science Mission Directorate. The MAST TAP endpoint was `https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync`. The supplied file `neigh` came from this query.

```sql
SELECT TOP 10000 target_name,s_ra,s_dec,obs_id FROM ivoa.obscore
WHERE s_ra BETWEEN 43.298 AND 43.798 AND s_dec BETWEEN 5.633 AND 6.133
AND obs_collection='HLSP' AND obs_id like 'hlsp_tess-spoc%'
```

Copy `neigh`, `choose.py`, `tessfetch.py` and `gettess.py` together. With Requests and Astropy installed, run `python3 tessfetch.py`, `python3 choose.py`, then `python3 gettess.py`. The sector 4 TESSMAG and header positions set the comparison sample. Compare the [FITS hashes](tess_files.csv). The six columns in each `tess.npz` array are TIME (BJD minus 2457000), PDCSAP_FLUX, SAP_FLUX, QUALITY, MOM_CENTR1 and MOM_CENTR2. Each array name is the letter t followed by a TIC identifier, underscore and sector number. Target product list in [mast.csv](mast.csv).

**Infrared.** The earlier Hestia-2 motion study supplies unWISE source IDs and fluxes. Copy `getcolor.py` and run `python3 getcolor.py /path/to/infraredmotion` for a subset from the original `controls.csv` and `unwise.csv`. [Meisner et al. (2023)](https://doi.org/10.3847/1538-3881/aca2ab), [unWISE Time-Domain Catalog](https://doi.org/10.26131/IRSA580). This research used the NASA/IPAC Infrared Science Archive, funded by NASA and operated by Caltech. WISE is a joint project of UCLA and JPL/Caltech, funded by NASA.

**Calibration.** [W1](https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/figures/RSR-W1.txt) and [W2](https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/figures/RSR-W2.txt) per-photon response tables from Wright et al. (2010). `response_query.py` retrieves them. [CALSPEC Vega](https://ssb.stsci.edu/trds/calspec/alpha_lyr_stis_011.fits) spectrum at STScI, original SHA256 `60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa`. From extension 1 take WAVELENGTH and FLUX for 20000 < WAVELENGTH < 85000 Å. The supplied `vega.csv` is that subset, flux in erg s⁻¹ cm⁻² Å⁻¹.

**Cross-survey comparison.** [M. Bulutoglulari (2026), ULKER22 Technical Note 1](https://doi.org/10.5281/zenodo.24761297), CC BY 4.0 per the note. Original [archive](https://zenodo.org/api/records/24761297/files/ulker22-gaia-dr4-5628404318169472_zenodo_upload.zip/content) MD5 `a3bff1db09c3245ae00e13d553daf623` verified. The unchanged Zwicky Transient Facility table ending `ztf_all_bands_raw.csv` and visit table ending `neowise_visits.csv` are supplied as `ztf.csv` and `neowise.csv`. The original archive is the source for these two files. The direct IRSA ZTF request and Gaia epoch query timed out. Gaia DR3 classifier and empty rotation-model results are from the [ESA Gaia archive](https://gea.esac.esa.int/archive/) tables gaiadr3.vari_classifier_result and gaiadr3.vari_rotation_modulation for source_id 5628404318169472. Gaia data were processed by the Gaia Data Processing and Analysis Consortium.
