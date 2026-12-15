import requests,sys,json,hashlib
from pathlib import Path
url='https://irsa.ipac.caltech.edu/TAP/sync'
def get(key,q):
 r=requests.get(url,params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC=200000),timeout=(6,170))
 print(r.status_code,len(r.content),r.content[:180],flush=True)
 if not r.ok or r.content.startswith(b'<'):return
 (Path('..')/'raw'/(key+'.csv')).write_bytes(r.content)
 (Path('..')/'raw'/(key+'.json')).write_text(json.dumps(dict(url=r.url,sha256=hashlib.sha256(r.content).hexdigest()),indent=2)+'\n')
if __name__=='__main__':
 fields='ra,dec,mjd,w1mpro,w2mpro,w1sigmpro,w2sigmpro,qual_frame,qi_fact,saa_sep,moon_masked,cc_flags,ph_qual'
 region="CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',43.54827,5.88271,0.88))=1"
 epochs='((mjd>58490 AND mjd<58501) OR (mjd>60318 AND mjd<60324) OR (mjd>59587 AND mjd<59594))'
 q=f'SELECT {fields} FROM neowiser_p1bs_psd WHERE {region} AND {epochs} AND w2mpro<14.8'
 get("single",q)
