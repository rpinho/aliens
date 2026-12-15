from fetch import *
q={}
for tag,ra,dec in [('t',R,D),('ctrl',266.41683,-29.00781)]:
 q[tag+'sia']=('https://irsa.ipac.caltech.edu/SIA',dict(POS=f'CIRCLE {ra} {dec} 0.005',INSTRUMENT='IRAC',RESPONSEFORMAT='CSV',MAXREC=15))
 q[tag+'mastjw']=('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=f"SELECT TOP 30 obs_collection,instrument_name,em_min,em_max,obs_id FROM ivoa.obscore WHERE obs_collection='JWST' AND s_ra BETWEEN {ra-.25} AND {ra+.25} AND s_dec BETWEEN {dec-.25} AND {dec+.25}"))
 q[tag+'vsa']=('https://archive.eso.org/tap_obs/sync',dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=f"SELECT TOP 5 instrument,ra,dec FROM dbo.raw WHERE instrument='VIRCAM' AND ra BETWEEN {ra-1.5} AND {ra+1.5} AND dec BETWEEN {dec-1.5} AND {dec+1.5}"))
Path('sia.json').write_text(json.dumps(fetch(q),indent=2))
