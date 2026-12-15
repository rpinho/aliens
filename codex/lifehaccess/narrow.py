from fetch import *
sources['mast']='https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync'
def staged():
 out={}
 for tag,ra,dec in [('t',R,D),('ctrl',266.41683,-29.00781)]:
  bounds=f"ra BETWEEN {ra-.12} AND {ra+.12} AND dec BETWEEN {dec-.12} AND {dec+.12}"
  out[tag+'esoList']=tap('eso',"SELECT TOP 5000 instrument,dp_cat,dp_type,dp_tech,ra,dec,filter_path,lambda_min,lambda_max,prog_id,release_date,date_obs,access_url,dp_id,target FROM dbo.raw WHERE "+bounds+" AND dp_cat='SCIENCE'")
  for name in ['nirc2','nirc','lws','mosfire']:
   out[tag+name]=tap('keck',f"SELECT TOP 20 ra,dec,koaid,date_obs FROM koa_{name} WHERE "+bounds)
  where=f"1=INTERSECTS(s_region,CIRCLE('ICRS',{ra},{dec},0.005))"
  out[tag+'jwst']=tap('mast',f"SELECT TOP 30 obs_collection,instrument_name,em_min,em_max,obs_id FROM ivoa.obscore WHERE obs_collection='JWST' AND {where}")
  out[tag+'irac']=tap('irsa',f"SELECT TOP 30 obs_collection,instrument_name,em_min,em_max,obs_id FROM ivoa.obscore WHERE instrument_name LIKE '%IRAC%' AND {where}")
  out[tag+'nonspx']=tap('irsa',f"SELECT DISTINCT obs_collection,instrument_name FROM ivoa.obscore WHERE instrument_name<>'SPHEREx' AND {where}")
 return out
if __name__=='__main__':Path('narrow.json').write_text(json.dumps(fetch(staged()),indent=2))
