# Reproducibility and attribution

The [IRSA release guide](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-releases/) documents that DR1 and QR3 share a calibration pipeline. The [access guide](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-access/) describes SIA. The [SPHEREx spectrophotometry service](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/sp.html) can use supplied positions. This experiment instead fits image pixels with two free centroid coordinates and identifies them against propagated Gaia positions after fitting. A search window still conditions the match.

Metadata queries saved as spherex_dr1.csv and spherex_qr3.csv are [DR1](https://irsa.ipac.caltech.edu/SIA?COLLECTION=spherex_dr1&POS=circle+43.548375+5.88245+0.0004&BAND=4.4e-6+4.8e-6&RESPONSEFORMAT=CSV) and [QR3](https://irsa.ipac.caltech.edu/SIA?COLLECTION=spherex_qr3&POS=circle+43.548375+5.88245+0.0004&BAND=4.4e-6+4.8e-6&RESPONSEFORMAT=CSV). The footprint query is a candidate exposure list. Wavelength at a source is determined from the IMAGE and WCS-WAVE extensions in each file. The two files named files.json identify cutouts by their exposure URLs, dates and FITS SHA-256 checksums. Both fetch.py scripts encode center and size. The 56 inputs are common to both trials, with larger fields in outer/. There are no separate observations in one trial that were absent from the other.

Gaia target reference copied from the previous field study of DR3 5628404318169472. [ESA Gaia DR3 TAP](https://gea.esac.esa.int/tap-server/tap/sync) query for validation_gaia.csv was carried over from the late-W2 project.

```sql
SELECT source_id,ra,dec,pmra,pmdec,parallax,ruwe,phot_g_mean_mag,bp_rp
FROM gaiadr3.gaia_source
WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(43.5482728614,5.8827122388,0.88))
AND phot_g_mean_mag<16.5 AND ruwe <1.4 AND source_id != 5628404318169472
```

For optional reconstruction from public FITS use an absolute path to Python in PY. Save the original checkout before running the following, which regenerates stamp archives and tables. FITS bytes may change when IRSA reprocesses or reserializes products. Changed inputs should be assessed separately. Offline replay from the bundled stamps needs no network.

```sh
"$PY" -B fetch.py ../fits
"$PY" -B gates.py field ../fits
cd outer
"$PY" -B fetch.py ../../outerfits
"$PY" -B gates.py field ../../outerfits
"$PY" -B power.py
# Execute the next command only when the corresponding gates pass.
"$PY" -B gates.py open ../../outerfits
```

This study uses NASA SPHEREx public data from the NASA/IPAC Infrared Science Archive, administered at Caltech under NASA contract. SPHEREx is a JPL/Caltech project funded by NASA. The analysis also uses ESA Gaia data processed by DPAC. This is a private analysis, independent of the missions and archives.
