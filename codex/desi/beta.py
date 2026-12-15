"""Test local A-template contamination at the 7847 target. Also build same-position controls."""
from stack import *
from astropy.io import fits
from scipy.stats import spearmanr
raw=Path('../raw')
def nearby():
 hp='9048';h=fits.open(next(raw.glob('redrock*9048.fits')))
 f=h['FIBERMAP'].data;d=h['REDSHIFTS'].data
 assert np.array_equal(f['TARGETID'],d['TARGETID'])
 ra=(15+27/60+49.731/3600)*15;de=29+6/60+20.52/3600
 a=np.sin(np.deg2rad(f['TARGET_DEC']-de)/2)**2+np.cos(np.deg2rad(de))*np.cos(np.deg2rad(f['TARGET_DEC']))*np.sin(np.deg2rad(f['TARGET_RA']-ra)/2)**2
 dist=2*np.rad2deg(np.arcsin(np.sqrt(a)))*3600
 same=(d['SPECTYPE']=='STAR')&(d['SUBTYPE']=='A')&(abs(d['Z']-float(rows[-1]['redshift']))<.00004)
 tgt=(f['OBJTYPE']=='TGT')&(f['COADD_FIBERSTATUS']==0)&(d['ZWARN']==0)
 annuli=[]
 for lo,hi in [(0,300),(300,600),(600,1200),(1200,5000)]:
  sel=(dist>lo)&(dist<=hi)
  annuli.append(dict(lo=lo,hi=hi,all_rows=sum(sel),all_matches=sum(same&sel),clean_tgt=sum(tgt&sel),clean_matches=sum(tgt&sel&same),all_tgt=sum((f['OBJTYPE']=='TGT')&sel),tgt_matches=sum((f['OBJTYPE']=='TGT')&sel&same)))
 writer('halo.csv',annuli)
 details={int(f['TARGETID'][i]):(dist[i],same[i],tgt[i]) for i in np.where(tgt)[0]}
 res=[];scores=[]
 for row in [r for r in rows if r['hp']==hp]:
  e=row['exp'];xs={}
  files=[fits.open(next(raw.glob('cframe-'+b+'*'+e+'*'))) for b in 'brz']
  fields=files[0]['FIBERMAP'].data;assert all(np.array_equal(h['FIBERMAP'].data['TARGETID'],fields['TARGETID']) for h in files)
  mats={b:[h[k].data for k in ['FLUX','IVAR','MASK','RESOLUTION']] for b,h in zip('BRZ',files)}
  w={b:h['WAVELENGTH'].data for b,h in zip('BRZ',files)}
  for j,t in enumerate(fields['TARGETID']):
   if t not in details or fields['FIBERSTATUS'][j]!=0:continue
   dist0,same0,_=details[t]
   if dist0>1200 or fields['FLUX_G'][j]>1.5:continue
   xs={b:Spec(w[b],*(a[j] for a in mats[b]),D[hp+b+'_TEMPLATE']) for b in 'BRZ'}
   x=xs['B'];win=(x.w>4400)&(x.w<5200)&(x.v>0)
   if sum(win)<700:continue
   blue=np.median(x.f[win])
   res.append(dict(exp=e,target=t,dist=dist0,match=int(same0),flux_g=fields['FLUX_G'][j],blue=blue,primary=xs['Z'].line(7847.5,False)[2],secondary=score(measure(xs,'Ha',7847.5,sub=False))))
  for h in files:h.close()
 writer('halo_controls.csv',res)
if __name__=='__main__':nearby()
