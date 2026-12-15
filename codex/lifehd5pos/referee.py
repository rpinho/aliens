from frames import *
def predict(tag):
 z=np.load(tag+'.npz');keys=z['keys']
 ok,B,snr,bg=quality(z['stamps'],z['flags'],z['errors'])
 M=z['meta'][ok];psf=z['psf'];Z=z['stamps'][ok,2:7,2:7].reshape(-1,25).astype(float)-bg[ok,None];B=B[ok]
 k=M[:,5].astype(int);width=M[:,6];frames=M[:,0].astype(int);stars=keys[M[:,1].astype(int)]
 pos=st.positions(stars);q=read(tag+'_sky')
 bykey={(r['source'],int(r['frame'])):r for r in q if r['mode']=='epsf'}
 choose=np.array([int(r['row'])for r in bykey.values()])
 M=M[choose];B=B[choose];Z=Z[choose];k=k[choose];width=width[choose];frames=frames[choose];stars=stars[choose]
 pos=pos[choose]
 assert all(int(r['frame'])==f and r['source']==s for r,f,s in zip(bykey.values(),frames,stars))
 D=np.empty((len(k),2,2))
 for i in np.unique(frames):
  header=fits.Header.fromstring(z['header'][i-31].decode())
  w=WCS(header);ix=(frames==i);xy=M[ix,2:4];p=pos[ix]
  fac=np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*3600
  D[ix]=np.stack([(w.all_pix2world(xy+d,0)-w.all_pix2world(xy-d,0))*fac/2 for d in ((1,0),(0,1))],axis=-1)
 def tmpl(uv,m):
  if m=='epsf':return template(psf,k,*uv.T)[0]
  return np.exp(-.5*((x-uv[:,0:1])**2+(y-uv[:,1:2])**2)/width[:,None]**2)/(2*np.pi*width[:,None]**2)
 def diff(Q):
  return np.einsum('nij,nj->ni',D,Q['gaussian'][:,:2]-Q['epsf'][:,:2])@u
 inner=B&((abs(x)<=1)&(abs(y)<=1))
 assert inner.sum()==9*len(k)
 amp=(Z*B).sum(axis=1)
 err={};sims={}
 for label,mask,evaluation in [('full',B,B),('hold',inner,B&~inner)]:
  fits0={m:fit(Z,mask,psf,k,width,m)for m in modes}
  for m in modes:
   q=fits0[m]
   pred=tmpl(q[:,:2],m)*q[:,2:3]
   val=np.where(B,Z-pred,0)
   off=(mask*val).sum(axis=1)/mask.sum(axis=1)
   err[m,label]=np.sqrt((evaluation*(val-off[:,None])**2).sum(axis=1)/evaluation.sum(axis=1))/amp
  if label=='full':
   sims['obs']=diff(fits0)
   for profile in modes:
    ics=tmpl(fits0['epsf'][:,:2],profile)
    fitted={m:fit(ics,B,psf,k,width,m)for m in modes}
    sims[profile]=diff(fitted)
   assert np.isfinite(sims['obs']).all()
 rows=[]
 for j,k0 in enumerate(stars):
  r=bykey[k0,frames[j]]
  rows.append(dict(source=k0,frame=frames[j],unused=int(r['untouched']),mjd=M[j,7],snr=r['snr'],obs=sims['obs'][j],single_e=sims['epsf'][j],single_g=sims['gaussian'][j],r_e=err['epsf','full'][j],r_g=err['gaussian','full'][j],h_e=err['epsf','hold'][j],h_g=err['gaussian','hold'][j]))
 return rows
def main():
 rows=predict('field')+predict('object')
 group=defaultdict(list)
 for r in rows:
  if r['source']!=ID:group[r['frame']].append(r)
 centers={f:np.nanmedian(np.array([[r[c]for c in ('obs','single_e','single_g')]for r in data]),axis=0)for f,data in group.items()}
 for r in rows:
  r['dobs'],r['de'],r['dg']=np.array([r[c]for c in ('obs','single_e','single_g')])-centers[r['frame']]
 save('ref_frames',rows)
 out=[]
 for cut in ['unused','all','summer25','winter','summer26']:
  for b,label in [(0,'field'),(80,'bright'),(0,'target')]:
   sample=[r for r in rows if (r['source']==ID)==(label=='target')and float(r['snr'])>=b and {'unused':r['unused']==1,'all':True,'summer25':r['mjd']<61000,'winter':61000<=r['mjd']<61200,'summer26':r['mjd']>=61200}[cut]]
   a=np.array([[r[c]for c in ('dobs','de','dg','r_e','r_g','h_e','h_g')]for r in sample])
   ok=np.isfinite(a).all(axis=1)
   Y,E,G,RE,RG,HE,HG=a[ok].T
   out.append(dict(cut=cut,sample=label,total=len(ok),n=sum(ok),nstars=len(set(r['source']for r in sample)),obs=np.median(Y),single_e=np.median(E),single_g=np.median(G),corr_e=np.corrcoef(Y,E)[0,1],corr_g=np.corrcoef(Y,G)[0,1],mae0=np.median(abs(Y)),maee=np.median(abs(Y-E)),maeg=np.median(abs(Y-G)),fit_ratio=np.median(RE/RG),hold_ratio=np.median(HE/HG),fit_count=sum(RE<RG),hold_count=sum(HE<HG)))
 save('referee',out)
if __name__=='__main__':main()
