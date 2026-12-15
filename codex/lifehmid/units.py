from short import *
def check():
 d=inputs(True)[ID];x,w,f,_=samples(d)
 t,r,limits=bounds(w,f,1.25)
 X,M,C=optical_obs()
 i=int(np.argmin(abs(x-61069.66197)))
 days=X[0]-x[i]
 assert np.isclose(days*24,11.185776265862)
 step=.25*days
 E=np.clip(step,*[v[:,i]for v in limits['ebv']])
 K=ext(w[i])[r];signal=bb(w[i],temps[t,None])
 maximum_scale=(1.25*f[i]/(signal*np.exp(-K*E[:,None]))).min(1)
 ratio=maximum_scale[:,None]*signal*np.exp(-K*E[:,None])/f[i]
 assert np.all(ratio>=1/1.25-1.e-7)and np.all(ratio<=1.25+1e-7)
 S=maximum_scale*np.exp(step)
 shifted=np.maximum(E-step,0)
 # Integrate flux in each passband, then apply empirical color response as flux powers.
 rates=[]
 for label in ['g','r']:
  p=Table.read('pass/'+label+'.xml',format='votable')
  u=np.array(p['Wavelength'])/10000
  z=np.array(p['Transmission'])/u
  B=bb(u[None,:],temps[t,None])*np.exp(-shifted[:,None]*ext(u)[r])
  rates.append(S*np.trapezoid(B*z,u,axis=1)/np.trapezoid(z,u))
 maxflux=np.max((rates[0]/3.631e6)*(rates[0]/rates[1])**(-C[0]))
 model=-2.5*np.log10(maxflux)
 estimated=float(read('short.csv')[0]['brightest_at025'])
 assert abs(model-estimated)<1e-5
 observed=np.power(10.,-M[0]/2.5);faint=np.power(10.,-(M[0]+.1)/2.5)
 assert M[0]+.10<estimated<15.25 and faint>maxflux and observed>faint
 assert np.isclose(observed/maxflux,10**(.4*(model-M[0])))
 assert observed/maxflux>2.2 and faint/maxflux>2.
 assert len(read('external.csv'))==43 and max(float(q['excess'])for q in read('external.csv'))<.1
 assert all(float(r['maxabs'])<.04 for r in read('gates_1.csv'))
 assert any(r['method']=='epsf' and float(r['factor'])==1.30 and float(r['tol'])==.10 and float(r['speed'])<.25 for r in read('certificates.csv'))
 write('sign.csv',[dict(g_min=model,g_measured=M[0],measured_over_allowed=observed/maxflux,faint_over_allowed=faint/maxflux,days=days,max_step=step)])
def verify():
 assert len(list(folder.glob('*sciimg.fits')))==14
 assert json.loads((folder/'lco.txt').read_text())['count']==0
 assert max(int(z['sector'])for z in json.loads((folder/'tess.txt').read_text())['results'])==71
 assert all('spherex'in q['obs_collection']for q in read(folder/'irsa.txt'))
 for key in ['euclid','eso']:
  t=(folder/(key+'.txt')).read_text()
  assert t.startswith('obs_collection,')and len(t.strip().splitlines())==1
 assert 'unsupported' in (folder/'mast2.txt').read_text()
 write('inputs.csv',[dict(file=p.name,sha=hashlib.sha256(p.read_bytes()).hexdigest())for p in sorted(folder.iterdir())if p.is_file()and p.name!='transfer.log'])
if __name__=='__main__':check();verify()
