import requests
from pathlib import Path
query="SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',301.564386,44.456886,0.18)) AND phot_g_mean_mag<16 AND pmra IS NOT NULL"
r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=query),timeout=55);print(r.status_code,len(r.content));r.raise_for_status();Path('field.csv').write_bytes(r.content)
