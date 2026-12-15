from reduce import *
from scipy.ndimage import map_coordinates
def rows(name):return np.genfromtxt(name+'.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
def starname(s):return int(s.replace('HD',''))
def flux(s):
 tab=fits.open('ima_std_star_cat.tfits')[1].data
 val=tab['B10_7'][np.array([starname(x)==starname(s) for x in tab['STARS']])].item()
 txt=Path('zerop_cohen_Jy.txt').read_text().splitlines()
 # B10_7 position corrects for 3 fields per coordinate
 n=txt[0].split().index('B10_7')+4
 v=[float(r.split()[n])for r in txt[1:] if r.split()and r.split()[0]=='HD'+str(starname(s))]
 assert len(v)==1 and abs(v[0]-val)<.0001
 return val
def stats():
 b=rows('beams').reshape(3,4);f=np.array([flux(s)for s in b['obj'][:,0]])
 h=rows('observations');s=h[6:]
 assert ''.join(s['nod'])=='ABBA'*14
 print('science blocks',len(s)//4,'per-beam time (s)',np.sum(s['ndit']*s['dit'])/2)
 print('airmass/pwv/seeing/median_adu/int_rms')
 for k in ['am','pwv','seeing','median_adu','int_rms']:
  print(k,*(np.round(x,5)for x in [h[k].min(),h[k].max(),s[k].min(),s[k].max()]))
 print('flux Jy',f)
 print('r, stars (means), bracket mean/median/min/max, mJy/ADU(median)')
 for k in ['adu10','adu15','adu20','adu30','adu40','mean20','alt20']:
  a=b[k]/f[:,None];g=a[1:]
  print(k,*np.round([*a.mean(1),g.mean(),np.median(g),g.min(),g.max(),1000/np.median(g)],5))
 print('centroid, fwhms',np.round(b['moment_delta'].max(),4))
 xy=np.stack([b['x'],b['y']],axis=-1)
 diffx=xy[:,2:]-xy[:,:2];diffy=xy[:,1::2]-xy[:,::2]
 dx=diffx.mean(1);dy=diffy.mean(1)
 assert np.all(b['sign']==[-1,1,1,-1]) and np.all(np.abs(np.linalg.norm(np.concatenate([diffx,diffy],axis=1),axis=-1)-13/.0453)<4)
 c=xy.mean(1)
 for i in range(3):
  print(b[i,0]['obj'],'center',np.round(c[i],3),'13inX/Y',np.round(dx[i],3),np.round(dy[i],3),'FWHM range arcsec',round(.0453*b[i]['fwhm_min'].min(),3),round(.0453*b[i]['fwhm_max'].max(),3))
 print('midpoint shift pixels, arcsec',np.round(np.linalg.norm(c[1]-c[2])*np.array([1,.0453]),4))
 vx=np.median(dx,axis=0)*8/13;vy=np.median(dy,axis=0)*8/13
 print('scaled 8 arcsec (not calibrated at 8)',np.round(vx,4),np.round(vy,4))
 # Verify quantization scale against wrong-sample-count hypothesis
 for k in ['standard','manifest']:
  d=load(manifest(k)[0]);n=d[3].header['ESO DET FRAM NDIT'];u=d[3].data.astype(float)
  ratios=[np.median(abs(u*m-np.round(u*m)))for m in [n,7950-n]]
  print(k,'rounding residual',np.round(ratios,6))
  assert ratios[0]<.002 and ratios[1]>.2
 templates=[]
 yy,xx=np.mgrid[-40:41,-40:41];r2=yy**2+xx**2
 for i in [1,2]:
  p,q=[load(x)[3].data.astype(float)for x in manifest()[2*i:2*i+2]]
  st=[]
  for z in b[i]:
   img=map_coordinates(p-q,[yy+z['y'],xx+z['x']],order=3)*z['sign']/f[i]
   st.append(img-np.median(img[(r2>26**2)&(r2<=36**2)]))
  templates.append(np.mean(st,axis=0))
  print('template',i,'peak, radius20',round(templates[-1].max(),4),round(templates[-1][r2<=400].sum(),4))
 np.save('templates.npy',np.array(templates))
 np.save('separation.npy',np.array([vx,vy]))
if __name__=='__main__':stats()
