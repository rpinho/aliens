from motion import read,STAR,dump
from scipy.spatial import cKDTree
import numpy as np,hashlib
def col(rows,k):return np.array([float(r[k]or'NaN')for r in rows])
def angle(rows,date=None):
 a=col(rows,'ra');d=col(rows,'dec')
 if date is not None:
  a=a+col(rows,'pmra')*(date-2016)/3.6e6/np.cos(np.deg2rad(d))
  d=d+col(rows,'pmdec')*(date-2016)/3.6e6
 return np.column_stack([a,d])
def xyz(p):
 a,d=np.deg2rad(p.T)
 return np.column_stack([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)])
def match():
 ga={r['source_id']:r for k in ['larger','validation_gaia','gaia','target_reference']for r in read(k)}
 G=[r for s,r in sorted(ga.items())if r['bp_rp']and r['pmra']and r['pmdec']and r['parallax']and float(r['parallax'])>0 and float(r['ruwe'])<1.4]
 stars=np.array([r['source_id']for r in G]);assert STAR in stars
 tab=[read(c)for c in ['twomass','allwise']]
 ids=[];dist=[]
 for cat,date in zip(tab,[2000,2010.5]):
  tree=cKDTree(xyz(angle(cat)))
  d,I=tree.query(xyz(angle(G,date)),k=2);s=np.rad2deg(2*np.arcsin(d/2))*3600
  ids.append(I[:,0]);dist.append(s)
 d=np.stack(dist);rows=[]
 for i,g in enumerate(G):
  if d[:,i,0].max()>=1.5 or d[:,i,1].min()<=10:continue
  x,y=[c[k[i]]for c,k in zip(tab,ids)]
  if x['ph_qual']!='AAA'or x['cc_flg']!='000':continue
  if y['cc_flags'][:2]!='00'or float(y['w2snr']or 0)<20 or int(y['nb'])!=1 or int(y['ext_flg'])!=0:continue
  if float(y['w1mpro'])<=8 or float(y['w2mpro'])<=7:continue
  a=float(g['phot_g_mean_mag']);p=float(g['parallax']);k=g['source_id']
  rows.append(dict(id=k,group='target'if k==STAR else ('test'if int(hashlib.sha256(k.encode()).hexdigest(),16)%2 else 'train'),G=a,A=a+5*np.log10(p)-10,C=g['bp_rp'],plx=p,J=x['j_m'],H=x['h_m'],K=x['k_m'],W1=y['w1mpro'],W2=y['w2mpro'],sep1=d[0,i,0],sep2=d[1,i,0],wise=y['designation'],tmass=x['designation']))
 from collections import Counter
 first=Counter(r['wise']for r in rows);second=Counter(r['tmass']for r in rows)
 clean=[r for r in rows if first[r['wise']]==1 and second[r['tmass']]==1]
 print('nonexclusive',len(rows)-len(clean))
 rows=clean
 assert len(set(r['wise'] for r in rows))==len(rows)==len(set(r['tmass']for r in rows))
 dump('merged',rows)
if __name__=='__main__':
 match()
 rows=read('merged');P=col(rows,'plx');S=col(rows,'G');C=col(rows,'C');A=col(rows,'A')
 g=read('target_reference')[0];x=float(g['phot_g_mean_mag']);a=x+5*np.log10(float(g['parallax']))-10
 ok=(P>1.5)&(abs(A-a)<=2)&(abs(C-float(g['bp_rp']))<=.4)&(abs(S-x)<=2)
 for group in ('target','test','train'):
  m=np.array([r['group']==group for r in rows]);print(group,m.sum(),(ok&m).sum())
