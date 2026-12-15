# Public data sources and private reconstruction

The [IRSA release guide](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-releases/) specifies that DR1 and QR3 share a processing pipeline and supersede older quick releases. See also the [data access guide](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-access/) and [Explanatory Supplement](https://irsa.ipac.caltech.edu/data/SPHEREx/docs/SPHEREx_Expsupp.pdf). Both detectors within any dichroic pair and different releases can share calibration systematics.

The footprint data in spherex_dr1.csv and spherex_qr3.csv come from public [DR1](https://irsa.ipac.caltech.edu/SIA?COLLECTION=spherex_dr1&POS=circle+43.548375+5.88245+0.0004&BAND=1.8e-6+5.01e-6&RESPONSEFORMAT=CSV) and [QR3](https://irsa.ipac.caltech.edu/SIA?COLLECTION=spherex_qr3&POS=circle+43.548375+5.88245+0.0004&BAND=1.8e-6+5.01e-6&RESPONSEFORMAT=CSV) SIA GETs recorded in inventory.py. D3 through D5 yielded 55, 62 and 58 footprints respectively. Sorted chronologically for each detector, the odd-numbered exposures gave 28, 31 and 29 cutouts. files.json identifies each of these 88 images by SHA-256. Another 56 D6 cutouts, identified in d6.json, were carried over from the prior D6 study, which used the same query at 4.4e-6 through 4.8e-6 m. Duplicate observation IDs in different detectors are intentional. All files came from IRSA IBE with center=43.548375,5.88245 and size=1.07 degrees. Full detector coverage is not equivalent to an unflagged source measurement.

Gaia reference for DR3 5628404318169472 from the earlier field study, and validation_gaia.csv from [ESA Gaia DR3 TAP](https://gea.esac.esa.int/tap-server/tap/sync) using this query.

```sql
SELECT source_id,ra,dec,pmra,pmdec,parallax,ruwe,phot_g_mean_mag,bp_rp
FROM gaiadr3.gaia_source
WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(43.5482728614,5.8827122388,0.88))
AND phot_g_mean_mag<16.5 AND ruwe <1.4 AND source_id != 5628404318169472
```

Run replay.sh offline for the actual tests. For optional full FITS reconstruction, work on a copy, set PY to the absolute path of a Python interpreter with requirements.txt installed and run the following. Changed public FITS digests require a separate investigation.

```sh
"$PY" -B fetch.py ../fits
"$PY" -B fetch6.py ../d6fits
"$PY" -B -c "from phot import *; cut(Path('../fits'),Path('../d6fits'),False,False)"
"$PY" -B injection.py
"$PY" -B gate.py field
"$PY" -B tests.py
# Only if decision.json permits both wavelength pairs
"$PY" -B gate.py open ../fits ../d6fits
```

This work makes use of public NASA SPHEREx data distributed by the NASA/IPAC Infrared Science Archive, operated by Caltech under contract with NASA. SPHEREx is a JPL/Caltech project funded by NASA. It also uses ESA Gaia data processed by DPAC. This is a private project independent of these missions.
