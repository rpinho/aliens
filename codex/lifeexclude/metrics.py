from common import *
def run():
 print('stars',len(ids),'channels',np.unique(channels,return_counts=True),'within 1',sum(dist<1),'same ch within 1',sum((dist<1)&(channels==56)))
 print('manual deviations',sum(np.any(flag!=manual,axis=1)),np.sum(flag!=manual),'target cosmic aperture flags',np.sum((quality[0]&128)!=0))
 pix=np.load('pixels.npz');p=pixel_sums();w=blocks[-1]
 print('pixel minus light curve flag disagreements',sum(pix['flags']!=quality[0]),'bit256',sum(((pix['flags']&256)!=0)!=flag[0]))
 context=((cad>=51465-221)&(cad<=51685+221))&~manual
 stats=[];checks=[]
 for label,m in [('target',np.arange(len(ids))==0),('same',(ids!=8462852)&(channels==56)),('other',channels!=56)]:
  for when,j in [('block1',blocks[0]),('block2',blocks[1]),('block3',w),('side',context),('event',env)]:
   def arr(a):return a[m][:,j]
   ok=np.isfinite(arr(sap))
   q=np.isfinite(arr(pdc));b=arr(bg)
   dx=np.hypot(arr(cx),arr(cy))
   stats.append(dict(group=label,when=when,stars=sum(m),cadences=sum(j),manual=arr(flag).sum(),finiteSAP=ok.sum(),finitePDC=q.sum(),medianSAP=np.median(np.sum(ok,axis=1)),medianPDC=np.median(np.sum(q,axis=1)),cosmic_ap=np.mean((arr(quality)&128)!=0),cosmic_collat=np.mean((arr(quality)&8192)!=0),pointing_out=np.mean(dx>1),pointing_nan=np.mean(~np.isfinite(dx)),bg_med=np.nanmedian(b),median_unc=np.nanmedian(arr(err)/arr(sap))))
 for label,j in [('all',np.ones(len(t),bool)),('event',env),('block3',w),('side',context)]:
  for tag,x in p.items():
   use=j&np.isfinite(x)
   both=use&np.isfinite(sap[0]);ratio=x[both]/sap[0,both]
   checks.append(dict(region=label,mask=tag,N=j.sum(),finite=sum(use),coincide=sum(both),median=np.nanmedian(x[use]),ratio=np.median(ratio),mad=mad(ratio),maxerr=np.max(abs(ratio-1),initial=0)))
 write('stats.csv',stats);write('checks.csv',checks)
 by=[]
 for j in np.where(w)[0]:
  row=dict(cadence=cad[j],bkjd=t[j],event=int(env[j]),flags=int(quality[0,j]),sap=sap[0,j],pdc=pdc[0,j],background=bg[0,j],dx=cx[0,j],dy=cy[0,j],**{k:v[j]for k,v in p.items()})
  for key,m in [('same',(ids!=8462852)&(channels==56)),('else',channels!=56)]:
   row[key+'_good']=np.isfinite(sap[m,j]).sum();row[key+'_cosmic']=np.mean((quality[m,j]&128)!=0)
  by.append(row)
 write('cadence.csv',by)
 print('predicted center BKJD',round(C,6),'event cadence',cad[env][[0,-1]],'event samples',sum(env))
if __name__=='__main__':run()
