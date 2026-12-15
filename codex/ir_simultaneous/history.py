from near import *
from scipy.optimize import linprog
tol=np.log(1.25)
def model(w):
    n=len(w)
    return np.log(bb(w.reshape(1,-1),temps[:,None])).reshape(len(temps),1,n,2),ext(w.reshape(-1)).reshape(1,len(RV),n,2)
def intervals(y,k,maxE=3.,eps=tol):
    delta=k[...,0]-k[...,1]
    assert np.min(delta)>0 and np.min(k)>0
    center=(k[...,0]*y[...,1]-k[...,1]*y[...,0])/delta
    width=eps*(k[...,0]+k[...,1])/delta
    lo=np.maximum((y-eps).max(axis=-1),center-width)
    hi=np.minimum((y+k*maxE+eps).min(axis=-1),center+width)
    return lo,hi,center
def solve(y,k,maxE=3.,eps=tol):
    lo,hi,c=intervals(y,k,maxE,eps)
    feasible=(lo<=hi+1e-9).all(axis=-1)
    span=np.maximum(lo.max(axis=-1)-hi.min(axis=-1),0.)
    span=np.where(feasible,span,np.inf)
    return span
def check_lp(y,k,cap,eps):
    # Independent linear program with N scales, N reddenings and lower/upper scale endpoints.
    n=len(y);ncol=2*n+2;L=ncol-2;R=ncol-1
    a=[];b=[]
    for i in range(n):
        row=np.zeros(ncol);row[L]=1;row[i]=-1;a.append(row);b.append(0.)
        row=np.zeros(ncol);row[R]=-1;row[i]=1;a.append(row);b.append(0.)
        for j in range(2):
            row=np.zeros(ncol);row[i]=1;row[n+i]=-k[i,j]
            a.extend([row,-row]);b.extend([eps+y[i,j],eps-y[i,j]])
    obj=np.zeros(ncol);obj[L]=-1;obj[R]=1
    result=linprog(obj,A_ub=a,b_ub=b,bounds=[(None,None)]*n+[(0.,cap)]*n+[(None,None)]*2,method='highs')
    return result.fun if result.success else np.inf
def full_data(d):
    z=np.vstack(d)
    which=np.repeat([1,2,3],[len(v)for v in d])
    order=np.argsort(z[:,7])
    return z[order],which[order]
def parseobs(d):
    z,index=full_data(d)
    w=z[:,:2];flux=z[:,9:11]*area
    S,K=model(w)
    return z,index,w,flux,S,K,np.log(flux)-S
def classify():
    refs=inputs(False);table=[]
    for key,data in refs.items():
        z,i,w,f,S,K,y=parseobs(data)
        span=[]
        for a in [y,y+np.log(extra(w,2)),y+(i[:,None]==3)*np.log(2.)]:
            v=solve(a,K)
            span.append(np.exp(v.min()))
        table.append([key,len(w),*span])
    write('control_span.csv','source n min_scale_ratio injected_ratio gray_ratio',table)
    a=np.array([r[2:]for r in table]);N=10000
    q=a>1+1e-8;n=len(q)
    observed=q[:,0].mean();rate=q[np.random.default_rng(213653).integers(n,size=N)].mean(axis=0)
    ok=n>=30 and observed<=.05 and rate[0]<.05 and rate[1]>=.90
    Path('fixed.json').write_text(json.dumps(dict(open=bool(ok),stars=n,observed=float(observed),draws=N,direct=rate[0],injected=rate[1],gray=rate[2]),indent=2)+'\n')
def planted():
    rng=np.random.default_rng(59911)
    w=np.array([[.88,2.85],[1.23,4.05],[1.95,4.62],[.92,3.51],[1.45,4.15],[1.64,4.77]])
    S,K=model(w);n=len(w)
    table=[]
    for case,N in [('variable',3000),('impossible',3000),('signs',10000)]:
        valid=[];checked=0
        for _ in range(N//100):
            t=rng.integers(len(temps),size=100);r=rng.integers(len(RV),size=100)
            s0=S[t,0];k0=K[0,r]
            scale=rng.normal(7.,.8,(100,n,1));eb=rng.uniform(0,3,(100,n,1))
            noise=rng.uniform(-.19,.19,(100,n,2))
            if case=='signs':noise=.90*tol*rng.choice([-1.,1.],(100,n,2))
            data=s0+scale-k0*eb+noise
            if case=='impossible':
                # Shuffle the red channels and make one pair incompatible with every model.
                data[:,:,1]=np.take_along_axis(data[:,:,1],np.argsort(rng.random((100,n)),axis=1),axis=1)
                j=rng.integers(n,size=100)
                minimum=(S[...,1]-S[...,0]).min((0,1))
                data[np.arange(100),j,1]=data[np.arange(100),j,0]+minimum[j]-2.5*tol
            span=solve(data[:,None,None,:,:]-S,K)
            valid.extend(np.isfinite(span).any(axis=(1,2)))
            if checked<20:
                opt=check_lp(data[0]-s0[0],k0[0],3.,tol)
                np.testing.assert_allclose(opt,span[0,t[0],r[0]],atol=1e-7)
                checked+=1
        table.append([case,len(valid),sum(valid),np.mean(valid),checked])
    write('planted.csv','case n witnesses rate LPchecks',table)
    ok=table[0][3]>.99 and table[1][3]<.01 and table[2][3]>.99
    Path('witness_gate.json').write_text(json.dumps({'open':bool(ok)})+'\n')
if __name__=='__main__':classify();planted()
