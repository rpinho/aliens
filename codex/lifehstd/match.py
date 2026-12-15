from colors import *
from scipy.spatial import cKDTree
from collections import defaultdict,Counter
names=['twomass','allwise'];yr=[2000.,2010.5]
def xyz(ra,dec):
 a,d=np.deg2rad([ra,dec])
 return np.stack([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)],axis=-1)
def coord(r):return [float(r[k])for k in ['ra','dec']]
def position(g,date):
 a,b=coord(g)
 return a+float(g['pmra'])*(date-2016)/3.6e6/np.cos(np.deg2rad(b)),b+float(g['pmdec'])*(date-2016)/3.6e6
def controls():
 catalogs=[read('raw/'+name+'.csv')for name in names]
 trees=[cKDTree(xyz(*np.array([coord(r)for r in tab]).T)) for tab in catalogs]
 out=[];audit=[];stars=[]
 for site,cat,obs,frames in [('outer','larger','validation',[0,1,2,3]),('local','validation_gaia','controls',[1,3,5,7])]:
  gaia={r['source_id']:r for r in read(cat+'.csv')};counts=Counter()
  seen=defaultdict(dict)
  for r in read(obs+'.csv'):seen[r['source']][int(r['frame'])]=r
  positions=[]
  for k in sorted(seen):
   counts['observed']+=1
   assert k!='5628404318169472'
   if any(j not in seen[k]for j in frames):continue
   counts['complete']+=1
   g=gaia[k]
   if not g['bp_rp']or abs(float(g['bp_rp'])-1.3538151)>.50:continue
   counts['color']+=1
   if min(float(seen[k][j]['peak_snr']) for j in frames)<=15:continue
   counts['snr']+=1
   if not g['pmra']or not g['pmdec']:continue
   counts['motion']+=1
   coords=np.array([position(g,t)for t in yr])
   positions.append(coords)
   (d1,i1),(d2,i2)=[t.query(xyz(*q),k=2)for t,q in zip(trees,coords)]
   d=np.rad2deg(2*np.arcsin(np.array([d1,d2])/2))*3600
   if d[:,0].max()>1.5 or d[:,1].min()<=1.5:continue
   counts['unique']+=1
   if d[:,1].min()<=10:continue
   counts['isolation']+=1
   a,b=[c[i[0]]for c,i in zip(catalogs,[i1,i2])]
   if a['ph_qual']!='AAA'or a['cc_flg']!='000':continue
   counts['psc']+=1
   if b['cc_flags'][:2]!='00'or not b['w2snr']or float(b['w2snr'])<15 or int(b['nb'])!=1 or int(b['ext_flg'])!=0:continue
   counts['wise']+=1
   if float(b['w1mpro'])<=8 or float(b['w2mpro'])<=7:continue
   counts['usable']+=1
   data=[float(a[j])for j in ['j_m','h_m','k_m']]+[float(b[j])for j in ['w1mpro','w2mpro']]+[float(g['bp_rp'])]
   stars.append(dict(site=site,source=k,psc=a['designation'],wise=b['designation'],sep1=d[0,0],sep2=d[1,0],nearest=d[:,1].min(),j=data[0],h=data[1],k=data[2],w1=data[3],w2=data[4],bp_rp=data[5]))
   out.append((k,site,data,seen[k],frames))
  rng=np.random.default_rng(9637);n=16384
  z=np.array(positions)[rng.integers(len(positions),size=n)]
  angle=rng.uniform(0,2*np.pi,n);rad=rng.uniform(30,180,n)/3600
  z[:,:,0]+=(rad*np.cos(angle))[:,None]/np.cos(np.deg2rad(z[:,:,1]))
  z[:,:,1]+=(rad*np.sin(angle))[:,None]
  false=np.array([t.query(xyz(*z[:,j,:].T))[0]<np.deg2rad(1.5/3600)for j,t in enumerate(trees)])
  if site=='outer':assert counts['snr']==243
  audit.append(dict(site=site,**counts,shifted=n,psc_bad=false[0].sum(),wise_bad=false[1].sum(),both_bad=np.sum(false.all(0))))
 write('counts.csv',audit);write('anchors.csv',stars)
 return out
if __name__=='__main__':controls()
