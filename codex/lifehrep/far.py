from blind import *
from scipy.spatial import cKDTree
def main():
 a=read('larger.csv');sky=SkyCoord([float(r['ra'])for r in a],[float(r['dec'])for r in a],unit='deg')
 source=SkyCoord(43.548375,5.88245,unit='deg')
 sep=sky.separation(source).deg
 close=sky.match_to_catalog_sky(sky,nthneighbor=2)[1].arcsec
 excluded=set(D.G)
 for j,r in enumerate(a):
  if sep[j]<.77 or r['source_id']in excluded or not all(r[k]for k in ['bp_rp','parallax','pmra','pmdec'])or close[j]<=20:continue
  if not 8<=float(r['phot_g_mean_mag'])<=16 or not float(r['parallax'])>0:continue
  if np.hypot(float(r['pmra']),float(r['pmdec']))>200:continue
  if abs(float(r['bp_rp'])-1.3538151)>.5:continue
  D.G[r['source_id']]=r
 D.REF=sorted(set(D.G)-excluded)
 assert D.ID not in D.REF
 D.cut(folder,folder,False,False,True)
 D.measure(False,False,True)
 a=read('validation.csv')
 # Map the two observed D6 indices to 4 and 5 only for colors().
 for r in a:
  if int(r['frame'])>=2:r['frame']=str(int(r['frame'])+2)
 out=[]
 for i in [0,1]:
  c1,c2=[colors(a,i,m)for m in ['aperture','epsf']]
  keys=sorted(set(c1)&set(c2))
  ratios=np.array([[c1[k],c2[k]]for k in keys])
  j=len(keys)//2
  med=np.median(ratios[:j],axis=0)
  hold=ratios[j:]/med
  rng=np.random.default_rng(3688+i);draw=hold[rng.integers(0,len(hold),8192)]
  perm=np.c_[draw[:,0],rng.permutation(draw[:,1])]
  out.append(dict(frame=(i+1)*2,ntrain=j,ntest=len(hold),ap=med[0],epsf=med[1],ap_false=sum(hold[:,0]>1.5),psf_false=sum(hold[:,1]>1.5),both_false=sum(hold.min(1)>1.5),false=np.mean(draw.min(1)>1.5),power=np.mean(draw.min(1)*2>1.5),reversed=np.mean(draw.min(1)*.5>1.5),scramble=np.mean(perm.min(1)>1.5)))
 write('validation_gate.csv',out)
 passed=all(q['ntest']>=10 and q['false']<.01 and q['both_false']/q['ntest']<.01 and q['power']>.9 for q in out)
 Path('revised.txt').write_text(str(passed)+'\n')
if __name__=='__main__':main()
