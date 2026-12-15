"""Post-construction optical lower bound conditional on a common smooth shape."""
from witness import *
times=[61069.66197,61070.74920]
@lru_cache
def form(band):
    p=Table.read('pass/'+band+'.xml',format='votable')
    w=np.asarray(p['Wavelength'])*1e-4
    response=np.asarray(p['Transmission'])/w
    d=np.diff(w);wt=.5*(np.r_[0,d]+np.r_[d,0])*response
    return bb(w[None,:],temps[:,None])*wt/wt.sum(),ext(w)
def apparent(t,r,s,e,band):
    b,k=form(band)
    return magnitudes(np.exp(s)*np.sum(np.exp(-e[:,None]*k[r])*b[t],axis=1))
def limits(d,label,factor):
    z,index,w,f,S,K,y=parseobs(d)
    idx=[np.argmin(abs(z[:,7]-t))for t in times]
    if any(abs(z[i,7]-t)>1./86400 for t,i in zip(times,idx)):return None
    eps=np.log(factor)
    t,r=np.where(np.isfinite(solve(y,K,3,eps)))
    if len(t)==0:return [label,factor,0,np.nan,np.nan]
    values=[]
    for j,pos in enumerate(idx):
        residual=y[t,0,pos];k=K[0,r,pos]
        delta=k[:,0]-k[:,1]
        e0=(residual[:,1]-residual[:,0])/delta
        if j==0:
            e=np.maximum(0.,e0-2*eps/delta);s=np.min(residual+k*e[:,None]+eps,axis=1)
        else:
            e=np.minimum(3.,e0+2*eps/delta);s=np.max(residual+k*e[:,None]-eps,axis=1)
        assert np.max(abs(residual+k*e[:,None]-s[:,None]))<=eps+1e-8
        assert np.all(e>=-1e-8) and np.all(e<=3.+1e-8)
        for band in ['g','r']:
            assert np.all(form(band)[1][r].min(axis=1)>k.max(axis=1))
        values.append(np.stack([apparent(t,r,s,e,b)for b in ['g','r']],axis=1))
    return [label,factor,len(t),*(values[0]-values[1]).min(axis=0)]
if __name__=='__main__':
    assert json.loads(Path('witness_gate.json').read_text())['open']
    out=[]
    for k,v in inputs(False).items():
        row=limits(v,k,1.25)
        if row:out.append(row)
    data=inputs(True)[ID]
    target=[limits(data,ID,f)for f in [1.15,1.20,1.25,1.30,1.35,1.40,1.5]]
    header='source tolerance feasible_shapes minimum_delta_g minimum_delta_r'
    write('control_bounds.csv',header,out)
    write('prediction_bounds.csv',header,target)
    print('matching control stars',len(out))
