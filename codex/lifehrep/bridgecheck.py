from replace import *
from short import direct
def main():
 d=inputs(True)[ID]
 sm=[]
 for q in read('models.csv'):
  alt=change(d if q['method']=='aperture'else profile(d),q['method'],q['frames'])
  x,w,f,p=samples(alt)
  path=[v for v in read('paths.csv')if v['method']==q['method']and v['frames']==q['frames']and v['factor']==q['factor']]
  s,e,t=[np.array([float(k[key])for k in path])for key in ['lnscale','ebv','time']]
  assert np.all((e>=-1.e-6)&(e<=3+1.e-6))
  k=np.array([np.argmin(abs(t-z))for z in x])
  assert np.max(abs(t[k]-x))<1.e-7
  T=float(path[0]['T']);R=float(path[0]['rv'])
  pred=bb(w,T)*np.exp(s[k,None]-e[k,None]*ext(w.ravel())[np.where(rv==R)[0][0]].reshape(w.shape))
  assert max(np.max(pred/f),np.max(f/pred))<=float(q['factor'])+1.e-5
  assert np.max(abs(np.diff([s,e]))/np.diff(t))<=float(q['upper'])+1.e-5
  Y,Z,_=optical_obs()
  pos=np.array([np.argmin(abs(t-z))for z in Y])
  observed=direct(path[0],s[pos],e[pos],'PS1')
  assert np.max(abs(observed-Z))<=.100001
  for tag in q['frames']:
   row=next(r for r in read('candidate.csv')if int(r['frame'])==int(tag)-1)
   # Evaluate each actual time in selected alternative independently.
   ans=bridge(alt,q['method'],float(q['factor']),'PS1',float(row['mjd']))[0]
   sm.append(dict(ans,frames=q['frames'],individual=tag))
 write('single.csv',sm)
if __name__=='__main__':main()
