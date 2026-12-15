"""Independent robust local medians. No parity calibration, no per-frame common-mode estimate."""
from common import *
def analyze():
 f=np.load('matched.npz')
 ix=f['i'];v=f['v']
 ans=[]
 for name,x,ref in [('SAP',sap[channels==56],sap[channels==56]),('cal',v[:,0],v[:,0]),('raw',v[:,1],v[:,1]),('core',v[:,4],v[:,4])]:
  for day in [0,-8,8]:
   cent=C+day
   left=(t<cent-.60)&(t>cent-1.55);right=(t>cent+.60)&(t<cent+1.55)
   before=np.nanmedian(x[:,left],axis=1)
   after=np.nanmedian(x[:,right],axis=1)
   # Separate default from common-mode tests by using median floor and center-cut depth.
   keep=abs(t-cent)<.21
   mid=x[:,keep]
   pre=(before+after)/2
   norm=np.nanmedian(ref[:,keep],axis=1)
   diff=pre[:,None]-mid
   metric=np.nanmedian(diff,axis=1)/norm
   valid=(np.isfinite(mid).sum(1)>=6)&np.isfinite(metric)
   ctl=valid.copy();ctl[0]=False
   candidate=np.nanmedian((diff+.011*ref[:,keep]),axis=1)/norm
   false=(metric>=.0055)
   inject=(candidate>=.0055)
   ans.append(dict(series=name,offset=day,tested=sum(ctl),core_N=np.isfinite(mid[0]).sum(),target=metric[0],median=np.nanmedian(metric[ctl]),mad=mad(metric[ctl]),false=sum(false&ctl),recovered=sum(inject&ctl)))
 write('plateaus.csv',ans)
def compare():
 from recovery import split,sets,fit
 for name,ix,d,ref in sets():
  train,test,cal=split(ix)
  assert not (train&test|train&cal|test&cal).any()
  if name=='accepted':continue
  x=t-C
  estimates,support=fit(d,x,ref,cal)
  # Independent scalar fit for all mid-window targets. True injection changes only source flux.
  for i in range(len(d)):
   z=d[i]
   baseline=(abs(x)>.55)&(abs(x)<1.55)&(z>0)
   inside=(abs(x)<half)&(z>0)&(ref[i]>0)
   if not np.isfinite(estimates[0,i,0,0]):continue
   prediction=np.polyval(np.polyfit(x[baseline],z[baseline],1),x[inside])
   profile=np.clip((.4375-abs(x[inside]))/.18,0,1)
   for index,amp in [(0,0),(1,.011)]:
    zz=1-(z[inside]-ref[i,inside]*profile*amp)/prediction
    basis=profile*ref[i,inside]/prediction
    coeff=np.linalg.lstsq(basis[:,None],zz,rcond=None)[0][0]
    assert abs(coeff-estimates[0,i,index,0])<1.e-9,(name,i,index,coeff)
def check():
 assert len(ids)==len(set(ids))==140 and np.sum(channels==56)==105
 assert len(t)==4044 and np.all(np.diff(cad)==1)
 assert np.all(flag==manual) and np.array_equal(np.load('pixels.npz')['flags'],quality[0])
 assert len(np.where(env)[0])==44 and env.sum()==(env&manual).sum()
 assert np.all(np.isfinite(sap[channels==56][:,env]).sum(1)==20)
 assert not np.any(np.isfinite(pdc[:,manual]))
 q=pixel_sums()
 assert np.isfinite(q['calSAP'][env]).sum()==34 and np.isfinite(q['rawSAP'][env]).sum()==44
 good=env&np.isfinite(sap[0])
 assert np.allclose(q['calSAP'][good],sap[0,good],rtol=1e-6)
 assert np.sum(good&(t<C))==5 and np.sum(good&(t>C))==15
 table=list(csv.DictReader(open('central.csv')))
 for key,fp,recovery in [('SAP',1,7),('calSAP',0,9),('rawCore',1,15)]:
  r=[n for n in table if n['series']==key and n['correction']=='median' and n['id']!='8462852']
  assert sum(int(n['accepted'])for n in r)==fp and sum(int(n['recovered'])for n in r)==recovery
 for key in ['accepted','calSAP','rawCore','SAP']:
  r=[n for n in csv.DictReader(open('period.csv'))if n['series']==key and n['correction']=='median']
  assert len(r)==201 and not any(int(q['targethit']) for q in r)
  assert sum(np.isfinite(float(q['depth'])) for q in r)=={'accepted':0,'calSAP':201,'rawCore':201,'SAP':177}[key]
 print('Verified 140 cadence series, 49 pixel files, all three exclusion blocks, direct least-squares and conditional injection labels.')
if __name__=='__main__':analyze();compare();check()
