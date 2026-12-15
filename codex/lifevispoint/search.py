from query import *
windows='mjd_obs>60604.95 AND mjd_obs<60605.25'
fields="dp_id,access_url,datalink_url,date_obs,mjd_obs,dp_cat,dp_type,dp_tech,ob_id,prog_id,tpl_id,tpl_start,tpl_expno,tpl_nexp,tpl_seqno,origfile,filter_path,ra,dec,ra_pnt,dec_pnt,instrument,telescope,release_date"
s="SELECT "+fields+" FROM dbo.raw WHERE "
asks={'ut2':s+windows+" AND (telescope='ESO-VLT-U2' OR instrument='VISIR') ORDER BY mjd_obs",'ob':s+"ob_id IN (4013787,200353516,200353518,200353634) ORDER BY mjd_obs",'viscols':"SELECT column_name,description FROM TAP_SCHEMA.columns WHERE table_name='ist.visir'",'program':s+"prog_id='114.276B.002' ORDER BY mjd_obs",'acq':"SELECT TOP 10 dp_id,dp_type,dp_tech,tpl_id FROM dbo.raw WHERE instrument='VISIR' AND dp_cat='ACQUISITION' AND mjd_obs>60550 AND mjd_obs<60700"}
if __name__=='__main__':
 with ThreadPoolExecutor(3)as e:list(e.map(lambda k:query(k,asks[k]),asks))
