from fetch import *
import csv
q={}
for tag,ra,dec in [('t',R,D),('ctrl',266.41683,-29.00781)]:
 q[tag+'mastall']=('https://mast.stsci.edu/api/v0/invoke',{'request':json.dumps(dict(service='Mast.Caom.Cone',params=dict(ra=ra,dec=dec,radius=.1 if tag=='t'else .005),format='json',pagesize=1500,page=1))})
 q[tag+'omm']=tap('caom',f"SELECT TOP 25 obs_id,em_min,em_max,s_resolution,access_url FROM ivoa.obscore WHERE obs_collection='OMM' AND 1=INTERSECTS(s_region,CIRCLE('ICRS',{ra},{dec},.005))")
q['irsaobs']=tap('irsa','SELECT DISTINCT obs_collection,instrument_name FROM ivoa.obscore')
q['frame']=(list(csv.DictReader(open('../raw/tesoList')))[1]['access_url'],{})
Path('last.json').write_text(json.dumps(fetch(q),indent=2))
