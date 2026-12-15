from pair import *
from spectrum import *
from astropy.table import Table
from itertools import product
from dataclasses import dataclass
area=1.e9*(6.15/206264.806247)**2
magnitudes=lambda flux:-2.5*np.log10(flux/3.631e6)
def convert(g,r):
    color=(g[1]-r[1])/(1-g[2]+r[2])
    return np.array([g[1]+g[2]*color,r[1]+r[2]*color])
def adjacent(t,g,r):
    return max(abs(t-g),abs(t-r))*24<=2.5 and abs(g-r)*24<=1.25 and int(g)==int(r)
def source_catalog(keys):
    sky=positions(keys);vel=speed(keys)
    matches=defaultdict(lambda:defaultdict(list))
    for f in json.loads(Path('opt.json').read_text()):
        t=f['t']+15./86400
        path=Path('opt')/f['name']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==f['sha256']
        with fits.open(path)as h:
            head=h[0].header
            assert head['PCOLOR'].lower()=='g-r'
            if head['MAGZPRMS']>=.1:continue
            z=h[1].data
            coord=np.stack([z['ra'],z['dec']],axis=1)
            for k,x,v in zip(keys,sky,vel):
                delta=(coord-x)*np.array([np.cos(np.deg2rad(x[1])),1])*3600-v*((t-57388.5)/365.25)
                sep=np.linalg.norm(delta,axis=1)
                if sum(sep<=1.5)!=1:continue
                idx=int(np.argmin(sep));p=z[idx]
                if not (p['flags']==0 and p['flux']>0 and p['snr']>=20 and 0<p['sigmag']<=.08 and np.isfinite(p['mag'])):continue
                matches[k][f['band']].append((t,float(p['mag'])+head['MAGZP'],head['CLRCOEFF'],sep[idx],p['sigmag']))
    return matches
@dataclass
class Window:
    k:str
    day:int
    det:int
    z:np.ndarray
    f:np.ndarray
    opt:np.ndarray
def windows(hold):
    if hold and not json.loads(Path('gates.json').read_text()):raise RuntimeError('closed')
    ir=inputs(hold);opt=source_catalog(list(ir))
    out=[]
    for k,d in ir.items():
        best={}
        for g,r in product(opt[k]['zg'],opt[k]['zr']):
            day=int(g[0])
            for j,z in enumerate(d):
                for v in z:
                    t=v[7]
                    key=(day,j)
                    gap=max(abs(g[0]-t),abs(r[0]-t))
                    if not adjacent(t,g[0],r[0]) or (day in best and best[day][0]<=gap):continue
                    mag=convert(g,r)
                    f=np.r_[3.631e6*10**(-.4*mag),v[9:11]*area]
                    best[day]=(gap,Window(k,day,j+1,v,f,np.r_[*mag,g[3],r[3],g[4],r[4],(g[0]-t)*24,(r[0]-t)*24]))
        out += [v[1]for v in best.values()]
    return out
temps=np.r_[np.arange(2000,8050,100),np.arange(8500,20500,500),25000,30000]
def ext(w):return np.array([np.interp(w,W,a)for a in SCREEN])
@lru_cache
def optical_flux():
    vals=[]
    for band in ['g','r']:
        profile=Table.read('pass/'+band+'.xml',format='votable')
        w=np.asarray(profile['Wavelength'])*1.e-4
        r=np.asarray(profile['Transmission'])/w
        dw=np.diff(w)
        weights=.5*(np.r_[0,dw]+np.r_[dw,0])*r
        weights/=weights.sum()
        dim=np.exp(-ext(w)[:,None,:]*E[None,:,None])
        s=bb(w[None,:],temps[:,None])
        f=((s*weights)@dim.reshape(-1,len(w)).T).reshape(len(temps),len(RV),len(E))
        vals.append(np.log(f))
    return np.stack(vals,axis=3)
def infrared(w,eb=E):
    return np.log(bb(w[None,:],temps[:,None]))[:,None,None,:]-ext(w)[None,:,None,:]*eb[None,None,:,None]
def planck(w):
    return np.concatenate((optical_flux(),infrared(w)),axis=-1).reshape(-1,4)
def empirical(w,others):
    eb=np.r_[-E[1:15][::-1],E]
    flux=np.stack([np.r_[o.f[:2],o.f[2:]*bb(w,4500)/bb(o.z[:2],4500)]for o in others])
    attenuation=ext(np.r_[.48,.62,w])[:,None,:]*eb[None,:,None]
    return (np.log(flux)[:,None,None,:]-attenuation[None,:,:,:]).reshape(-1,4)
def fitshape(grid,f):
    residual=np.log(f)-grid
    lo=residual.min(axis=1);hi=residual.max(axis=1)
    j=(hi-lo).argmin()
    return residual[j]-.5*(lo[j]+hi[j])
def flexible(grid,f):
    residual=(np.log(f)-grid).reshape(-1,2,2)
    err=abs(residual[:,:,1]-residual[:,:,0])*.5
    return np.exp(np.max(err,axis=1).min())
def extra(w,factor):
    return 1+factor*(bb(w,800)/bb(4.70,800))/(bb(w,4500)/bb(4.70,4500))
def test(hold,methods):
    field=windows(False);own=windows(True)if hold else field
    scores=defaultdict(lambda:defaultdict(list))
    rows=[];metrics=[]
    for a in own:
        peers=[p for p in field if p.day==a.day and p.det==a.det and p.k!=a.k]
        if len(peers)<10:continue
        w=a.z[:2];waves=np.r_[.48,.62,w]
        rows.append([a.k,a.day,a.det,len(peers),a.z[7],*w,*a.opt,*a.f])
        for name in methods:
            grid=planck(w)if name=='planck'else empirical(w,peers)
            residual=fitshape(grid,a.f);factor=np.exp(abs(residual).max())
            metrics.append([a.k,a.day,a.det,name,factor,flexible(grid,a.f),*np.exp(residual)])
            scores[name,'observed'][a.k].append(residual)
            if not hold:
                for label,y in [('strong',a.f*extra(waves,2.)),('weak',a.f*extra(waves,.75)),('gray',a.f*[.25,.25,1.,1.])]:
                    scores[name,label][a.k].append(fitshape(grid,y))
    label='target' if hold else 'control'
    write(label+'_windows.csv','source day detector peers spx_mjd lambda_short lambda_long g r sep_g sep_r sigma_g sigma_r offset_g_h offset_r_h mJy_g mJy_r mJy_short mJy_long',rows)
    write(label+'_fits.csv','source day detector method factor free_gray_factor g_residual r_residual short_residual long_residual',metrics)
    if hold:
        if len(rows)<2:raise RuntimeError('insufficient target coverage')
        return
    tests=[];approved=[]
    for name in methods:
        keys=list(scores[name,'observed'])
        def worst(label):
            return np.stack([max(scores[name,label][k],key=lambda r:abs(r).max()) for k in keys])
        x=worst('observed');n=len(keys);N=10000
        rng=np.random.default_rng(52117);i=rng.integers(n,size=N);j=(i+rng.integers(1,n,size=N))%n
        good=n>=20
        for case,v in [('observed',x),('direct',x[i]),('scramble',x[i]*rng.choice([-1.,1.],(N,4))),('pairs',.5*(x[i]+x[j])),('strong',worst('strong')[i]),('weak',worst('weak')[i]),('gray',worst('gray')[i])]:
            y=np.exp(abs(v).max(axis=1));rate=np.mean(y>1.25)
            if case in ('direct','pairs','scramble'):good &= rate<.05
            if case=='observed':good &= rate<=.05
            if case=='strong':good &= rate>=.90
            tests.append([name,case,n,len(y),rate,*np.quantile(y,[.5,.9,1])])
        if good:approved.append(name)
    write('gates.csv','method case stars draws flags median p90 maximum',tests)
    Path('gates.json').write_text(json.dumps(approved)+'\n')
    print('approved',approved)
if __name__=='__main__':
    if sys.argv[1]=='field':test(False,['planck','empirical'])
    if sys.argv[1]=='open':
        allowed=json.loads(Path('gates.json').read_text())
        if not allowed:raise RuntimeError('closed')
        test(True,allowed)
