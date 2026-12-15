from core import *
def summary(q,V,F,T,idx=None):
 if idx is None:idx=np.ones(len(q),bool)
 sel=np.isfinite(V).all(axis=1)&idx
 g=[sel&(q==j)for j in [1,2,3]if (sel&(q==j)).sum()>=4]
 if len(g)<2 or sel.sum()<16:return None
 p=np.column_stack([V/F[:,None],T,V,F])
 return np.median([np.median(p[z],axis=0)for z in g],axis=0)
def recent(hold=False):
 out={}
 for m in ['epsf','gaussian']:
  d=defaultdict(list)
  for r in read('d/'+('holdout'if hold else'control')+'_measurements'):
   if r['mode']==m and (r['source']==ID or r['source']in common):d[r['source']].append(r)
  for k,v in d.items():
   q=arr(v,'season');t0=(arr(v,'mjd')-57388.5)/365.25
   V=np.column_stack([arr(v,'along'),arr(v,'across')]);f=fractions(arr(v,'wavelength'))
   out[m,k]=summary(q,V,f,speed*t0)
 return out
def remeasure(profile):
 f=np.load('d/field.npz');meta=f['meta'];keys=f['keys'];psf=f['psf']
 ok,mask,snr,bg=quality(f['stamps'],f['flags'],f['errors'])
 ids=keys[meta[:,1].astype(int)]
 sel=ok&np.isin(ids,common)
 M=meta[sel];Z=f['stamps'][sel,2:7,2:7].reshape(-1,25).astype(float)-bg[sel,None]
 B=mask[sel];stars=ids[sel];k=M[:,5].astype(int);width=M[:,6];frames=M[:,0].astype(int)
 f0=fractions(M[:,4]);season=np.digitize(M[:,7],[61000,61200])+1;T=speed*(M[:,7]-57388.5)/365.25
 D=np.empty((len(sel.nonzero()[0]),2,2))
 for i in np.unique(frames):
  wcs=WCS(fits.Header.fromstring(f['header'][i].decode()))
  where=frames==i;xy=M[where,2:4];sky=wcs.all_pix2world(xy,0)
  scale=np.column_stack([np.cos(np.deg2rad(sky[:,1])),np.ones(len(sky))])*3600
  D[where]=np.stack([(wcs.all_pix2world(xy+d,0)-wcs.all_pix2world(xy-d,0))*scale/2 for d in ((1,0),(0,1))],axis=-1)
 assert np.all((abs(np.linalg.det(D))>30)&(abs(np.linalg.det(D))<45))
 modes=['epsf','gaussian'];sol={m:fit(Z,B,psf,k,width,m)for m in modes}
 field=read('d/control_measurements')
 V={}
 for m in modes:
  loc={(r['source'],int(r['frame'])):[float(r['along']),float(r['across'])]for r in field if r['mode']==m}
  V[m]=np.array([loc.get((s,i),[np.nan]*2)for s,i in zip(stars,frames)])
 fit0=sol[profile]
 def tmpl(uv):
  if profile=='epsf':return template(psf,k,*uv.T)[0]
  return np.exp(-.5*((x-uv[:,0:1])**2+(y-uv[:,1:2])**2)/width[:,None]**2)/(2*np.pi*width[:,None]**2)
 prim=tmpl(fit0[:,:2])
 records=[]
 for label in ['null']+geom:
  sep=positions(label,stars);sep[:,0]-=T
  move=np.linalg.solve(D,(sep@rot.T)[...,None])[...,0]
  gain={'gain90':.9,'gain110':1.1,'null':0}.get(label,1.)
  sec=tmpl(fit0[:,:2]+move)
  blend=Z+np.nan_to_num((sec-prim)*fit0[:,2:3]*f0[:,None]*gain)
  for m in modes:
   new=fit(blend,B,psf,k,width,m)
   delta=np.einsum('nij,nj->ni',D,new[:,:2]-sol[m][:,:2])@rot
   for s in common:
    subset=stars==s;value=summary(season,V[m]+delta,f0,T,subset)
    if value is None:continue
    records.append(dict(profile=profile,mode=m,case=label,source=s,u=value[0],v=value[1],clock=value[2],along=value[3],cross=value[4],fraction=value[5]))
  print(profile,label,len(records),flush=True)
 save(profile,records)
if __name__=='__main__':
 import sys
 remeasure(sys.argv[1])
