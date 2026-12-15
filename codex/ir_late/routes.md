# Archive access record

On 2026-12-13 we used two public IRSA IBE metadata GETs with POS=43.54827,5.88271 and WHERE=band=2. The field center is rounded to about 0.01″ precision at the Gaia reference epoch. Repeat with `curl -fsSL -G URL -d POS=43.54827,5.88271 -d WHERE=band=2`. The saved IPAC tables retain scan and frame numbers, quality columns, times and corners. The correct time column is mjd_obs.

- [WISE All-Sky collection](https://irsa.ipac.caltech.edu/ibe/search/wise/allsky/4band_p1bm_frm) supplies early.tbl.
- [NEOWISE collection](https://irsa.ipac.caltech.edu/ibe/search/wise/neowiser/p1bm_frm) supplies frames.tbl. See [IRSA frame paths](https://irsa.ipac.caltech.edu/ibe/docs/wise/neowiser/p1bm_frm/).
- [NASA IRSA cloud access](https://irsa.ipac.caltech.edu/cloud_access/) provides the intensity FITS images through the public nasa-irsa-wise bucket. The complete paths, dates, sizes and SHA-256 digests are recorded in images.json. A direct source-table TAP attempt timed out at 24 seconds. That is a retrieval failure, never evidence of no source. The image route avoids needing any assumption that a single source-table position belongs to W2 alone.
- [SPHEREx SIA2 documentation](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-access/) describes the independent archival footprint query. We requested [DR1](https://irsa.ipac.caltech.edu/SIA?COLLECTION=spherex_dr1&POS=circle+43.548375+5.88245+0.0004&BAND=4.4e-6+4.8e-6&RESPONSEFORMAT=CSV) and [QR3](https://irsa.ipac.caltech.edu/SIA?COLLECTION=spherex_qr3&POS=circle+43.548375+5.88245+0.0004&BAND=4.4e-6+4.8e-6&RESPONSEFORMAT=CSV). SIA returns a detector footprint and band limits. Full detector coverage does not establish a valid pixel at any particular wavelength. The [SPHEREx spectrophotometry documentation](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/sp.html) describes forced photometry at supplied coordinates, unsuitable as a new position measurement by itself.

We used the earlier local Gaia DR3 reference sample from infraredmotion/gaia.csv and controls.csv. Their SHA-256 hashes are in src_hashes.txt. Run `python3 inventory.py /path/to/infraredmotion` to reconstruct gaia.csv. Its source IDs were selected by the earlier motion study, with known selection on previous infrared coverage and quality. No other analysis of later positions was imported.

This work uses data products from WISE, a joint project of UCLA and JPL/Caltech funded by NASA, and NEOWISE, a JPL/Caltech project funded by NASA's Planetary Science Division. We used the NASA/IPAC Infrared Science Archive, Gaia data processed by DPAC, and public SPHEREx metadata. SPHEREx is a project of JPL and Caltech funded by NASA.

The final disjoint Gaia set is [ESA Gaia DR3 TAP](https://gea.esac.esa.int/tap-server/tap/sync) output saved as validation_gaia.csv. We used GET with REQUEST=doQuery, LANG=ADQL, FORMAT=csv and this query.

```sql
SELECT source_id,ra,dec,pmra,pmdec,parallax,ruwe,phot_g_mean_mag,bp_rp
FROM gaiadr3.gaia_source
WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(43.5482728614,5.8827122388,0.88))
AND phot_g_mean_mag<16.5 AND ruwe <1.4 AND source_id != 5628404318169472
```

Of the returned stars 130 belong to the earlier reference bank. They are excluded from the final calibration. The final reference list is computed in validation.py. The source shortlist only excludes blends detectable in this Gaia comparison list. Optical or infrared companions below its limit may be unresolved.
