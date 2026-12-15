set -eu
url='https://nasa-irsa-wise.s3.us-west-2.amazonaws.com/unwise/neo7/catalogs/time_domain/healpix_k5'
curl -fsSL --max-time 480 "$url/unwise-neo7-time_domain-healpix_k5.parquet/healpix_k0=0/healpix_k5=9/part0.snappy.parquet" -o ../nine.parquet
curl -fsSL --max-time 20 "$url/md5sums.txt" | grep 'healpix_k0=0/healpix_k5=9/' > ../checksum9.txt
curl -fsSL --max-time 50 -G 'https://gea.esac.esa.int/tap-server/tap/sync' --data-urlencode 'REQUEST=doQuery' --data-urlencode 'LANG=ADQL' --data-urlencode 'FORMAT=csv' --data-urlencode 'QUERY=SELECT source_id,ra,dec,pmra,pmdec,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(43.5482728614,5.8827122388,0.8)) AND phot_g_mean_mag<16.5' > ../field.csv
