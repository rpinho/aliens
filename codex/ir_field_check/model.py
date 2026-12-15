import numpy as np
def design(t,d):return np.stack((np.ones_like(t),t,d,t*d),axis=-1)
def projection(X):
    q=np.linalg.qr(X,mode='reduced')[0]
    return np.eye(X.shape[-2])-q@q.swapaxes(-1,-2)
def screen(t,d,flux,cen,sig):
    """Input shapes batch x 17 [x two fluxes or x two coordinates], arcsec."""
    X=design(t,d)
    x,y=np.moveaxis(projection(X)@flux,-1,0)
    xx=(x*x).sum(-1);xy=(x*y).sum(-1);yy=(y*y).sum(-1)
    red=(xx>=17*.03**2)&(xy>=xx)&(xy>=.7*np.sqrt(xx*yy))
    f,g=flux[...,0],flux[...,1]
    ex=np.concatenate((X,f[...,None],(f*t)[...,None]),axis=-1)
    chi=np.zeros(len(t));small=np.zeros(len(t),bool)
    for k in range(2):
        c=cen[...,k]
        w=1/np.hypot(sig[:,None]*g,.02*c)
        q=np.linalg.qr(w[...,None]*ex,mode='reduced')[0]
        m=w*g*c
        u=(q.swapaxes(-1,-2)@m[...,None])[...,0]
        delta=(u[:,4:]**2).sum(-1)
        rss=((m-(q@u[...,None])[...,0])**2).sum(-1)
        small|=(rss/np.maximum(rss+delta,1e-30))**5.5<=.001
        chi+=delta
    return red,red&small&(chi>=20)
def inject(rng,t,d,noise,sig,case):
    n=len(t)
    z=rng.uniform(-np.sqrt(3),np.sqrt(3),size=t.shape)
    flux=np.stack((1.30+.06*z,1.22+.12*z),axis=-1)+rng.normal(size=noise.shape)*[.01,.02]
    c=noise.copy()
    if case in ('shift','flip'):
        c[:,:,0]+=.1*z*(1 if case=='shift' else d)
    elif case!='co':
        r=1.5 if case in ('shuffle','pair') else float(case)
        a=rng.uniform(0,2*np.pi,size=(n,1))
        pos=np.stack((r*np.cos(a)-.1*t,r*np.sin(a)+np.zeros_like(t)),axis=-1)
        moment=.12*z[...,None]*pos
        if case=='shuffle':
            order=np.argsort(rng.random(size=t.shape),axis=1)
            moment=np.take_along_axis(moment,order[...,None],axis=1)
        if case=='pair':
            moment=.12*rng.uniform(-np.sqrt(3),np.sqrt(3),size=t.shape)[...,None]*pos
        c+=(.6*pos+moment)/(1.22+.12*z)[...,None]
    return screen(t,d,flux,c,sig)
def preflight():
    rng=np.random.default_rng(2311)
    t=np.tile(np.linspace(-5,5,17),(10000,1));d=np.tile((-1.)**np.arange(17),(10000,1))
    # Scan-specific trends and collinear brightness cannot pass the red test.
    m=projection(design(t[:1],d[:1]))
    assert np.max(np.abs(m@design(t[:1],d[:1])))<1e-11
    z=np.sin(2*t[:1]);f=np.stack((1.3+.06*z,1.22+.12*z),-1)
    c=np.zeros((1,17,2));c[0,:,0]=(.6+.12*z[0])*(1-.1*t[0])/f[0,:,1]
    assert screen(t[:1],d[:1],f,c,np.array([.01]))[1][0]
    c[0,:,0]=(.2+.1*t[0])/f[0,:,1]
    assert not screen(t[:1],d[:1],f,c,np.array([.01]))[1][0]
    for case in ['co','shuffle','pair','2','shift','flip']:
        noise=.05*rng.normal(size=(len(t),17,2))
        red,flag=inject(rng,t,d,noise,np.full(len(t),.05),case)
        p=flag.sum()/red.sum()
        assert red.sum()>9700
        if case in ['co','shuffle','pair','flip']:assert p<.01
        elif case=='2':assert p>.8
        else:assert p>.5
        print(case,int(flag.sum()),int(red.sum()))
if __name__=='__main__':preflight()
