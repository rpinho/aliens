from cover import *
url='https://gea.esac.esa.int/tap-server/tap/sync'
q="""SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',78.44374,-25.18643,0.065)) AND phot_g_mean_mag<19.3 AND pmra IS NOT NULL"""
r=requests.get(url,params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=65);print(r.status_code,len(r.content));Path('gaia.csv').write_bytes(r.content)
