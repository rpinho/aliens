from cover import *
query="SELECT TOP 250 * FROM dr1.mer_catalogue_wide_survey WHERE 1=CONTAINS(POINT('ICRS',right_ascension,declination),CIRCLE('ICRS',78.44380169,-25.186525,0.002))"
r=requests.get(services['euclid'][0],params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=query),timeout=45)
print(r.status_code,len(r.content),r.text[:670]);r.raise_for_status()
Path('catalog.csv').write_bytes(r.content)
