from fetch import *
def query():
 out={}
 for inst in ['koa_nirc2','koa_nirc','koa_lws','koa_mosfire']:
  out['schema_'+inst]=tap('keck',f"SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='{inst}'")
 out['raweso']=tap('eso',"SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='dbo.raw'")
 out['ircam']=tap('irsa',"SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%irac%' OR table_name LIKE '%obscore%'")
 out['camera']=tap('caom',f"SELECT DISTINCT obs_collection, instrument_name FROM ivoa.obscore WHERE 1=INTERSECTS(s_region,CIRCLE('ICRS',{R},{D},.005))")
 out['vista']=tap('eso',f"SELECT TOP 50 instrument,dp_tech,ra,dec FROM dbo.raw WHERE instrument='VIRCAM' AND ra BETWEEN {R-1.5} AND {R+1.5} AND dec BETWEEN {D-1.5} AND {D+1.5}")
 out['esoIR']=tap('eso',f"SELECT TOP 50 instrument,dp_tech,ra,dec FROM dbo.raw WHERE ra BETWEEN {R-.15} AND {R+.15} AND dec BETWEEN {D-.15} AND {D+.15}")
 for name,baseurl in [('UKIRT','https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync'),('MAST','https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync'),('JV','https://mast.stsci.edu/vo-tap/api/v0.1/jwst/sync')]:
  out[name]=(baseurl,dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY='SELECT table_name FROM TAP_SCHEMA.tables'))
 return out
if __name__=='__main__':Path('nodes.json').write_text(json.dumps(fetch(query()),indent=2))
