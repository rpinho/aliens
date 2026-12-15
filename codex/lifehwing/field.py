import standard as s
from standard import *
from scipy.spatial import cKDTree
def read(k):return list(csv.DictReader(open(k+'.csv')))
def save(k,r):
 if not r:return
 with open(k+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=r[0],lineterminator='\n');w.writeheader()
  for q in r:w.writerow({u:'%.10g'%v if isinstance(v,(np.floating,float))else v for u,v in q.items()})
def xyz(c):
 a,d=np.deg2rad(c).T
 return np.column_stack([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)])
def position(r):
 a=float(r['ra']);b=float(r['dec'])
 return [a-5.5*float(r['pmra'])/np.cos(np.deg2rad(b))/3.6e6,b-5.5*float(r['pmdec'])/3.6e6]
def candidates():
 old=set(q['source_id']for q in read('validation_gaia'))|{ID}
 gaia=read('larger')
 g=xyz(np.array([[float(r['ra']),float(r['dec'])]for r in gaia]))
 nearby=cKDTree(g).query(g,k=2)[0][:,1]*206264.806
 sep=np.linalg.norm(g-xyz(positions([ID])),axis=1)*57.29578
 rows=[q for r,q,d in zip(nearby,gaia,sep)if d>.80 and r>20 and q['source_id']not in old and q['bp_rp'] and 8<=float(q['phot_g_mean_mag'])<=16 and q['parallax']and float(q['parallax'])>0 and q['pmra']and q['pmdec']and np.hypot(float(q['pmra']),float(q['pmdec']))<=200]
 catalog=read('allwise')
 C=cKDTree(xyz(np.array([[float(q['ra']),float(q['dec'])]for q in catalog])))
 d,j=C.query(xyz(np.array([position(q) for q in rows])),k=2)
 dist=d*206264.806
 out={}
 for k,g in enumerate(rows):
  if not (dist[k,0]<1.5 and dist[k,1]>10):continue
  q=catalog[j[k,0]]
  if q['cc_flags'][:2]!='00'or q['nb']!='1'or q['ext_flg']!='0'or not q['w2snr']or float(q['w2snr'])<15:continue
  if not float(q['w1mpro'])>8 or not 7<float(q['w2mpro'])<13.276:continue
  s.G[g['source_id']]=g
  out[g['source_id']]=dict(source=g['source_id'],w2=float(q['w2mpro']),sep=dist[k,0],designation=q['designation'],ra=g['ra'],dec=g['dec'])
 assert not old&set(out)
 assert len({q['designation']for q in out.values()})==len(out)
 s.REF=sorted(out)
 save('stars',list(out.values()))
 return out
if __name__=='__main__':
 A=candidates()
 print(len(A),sum(abs(r['w2']-10.276)<1.5 for r in A.values()))
