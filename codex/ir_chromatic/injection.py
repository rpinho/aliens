from phot import *
from scipy.ndimage import map_coordinates,spline_filter
from concurrent.futures import ThreadPoolExecutor
BANDS=[3,5,6]
MODES=['epsf','gaussian']
F={3:0.,5:.57,6:2/3}
def tests(d):return np.stack([d@U<-.4,np.linalg.norm(d,axis=-1)>.5],axis=-1)
def estimates(img,psf,k,width,origin,rotate,n):
    out=[]
    for m in MODES:
        fitpos=fit(img,np.ones_like(img,bool),psf,k,width,m)
        dr=fitpos[:,:2]-origin
        dr[~np.isfinite(fitpos[:,2])]=np.nan
        out.append(np.einsum('nij,nj->ni',rotate,dr).reshape(n,3,4,2))
    return np.stack(out)
def summarize(delta,d):
    if d==6:
        r=delta.reshape(2,-1,12,2)
        return np.nanmedian(r,axis=2)
    return np.nanmedian(delta,axis=2)
def batch(case,i,eligible,psf,truth,mats):
    rng=np.random.default_rng(739543+i)
    name,sep,f3=randoms[case]
    n=125;count=n*12
    angles=rng.uniform(0,np.pi*2,n)
    offset=sep*np.column_stack([np.cos(angles),np.sin(angles)])
    if case=='fixed':offset=-sep*np.broadcast_to(U,(n,2))
    pos={}
    for d in BANDS:
        data=np.concatenate([g[rng.integers(len(g),size=(n,4))]for g in eligible[d]],axis=1).reshape(count,-1)
        r=mats[data[:,0].astype(int)]
        k=data[:,5].astype(int);width=data[:,6]
        origin=rng.uniform(-.5,.5,(count,2))+np.linalg.solve(r,np.broadcast_to(1.05*U,(count,2))[...,None])[...,0]
        other=origin+np.linalg.solve(r,np.repeat(offset,12,axis=0)[...,None])[...,0]
        def render(u):
            xx=16+5*(x-u[:,0,None]);yy=16+5*(y-u[:,1,None])
            return 25*map_coordinates(truth,[np.broadcast_to(k[:,None],xx.shape),yy,xx],order=3,prefilter=False,mode='constant')
        f=f3+F[d]*(1-f3)
        image=(1-f)*render(origin)+f*render(other)
        image+=rng.normal(size=image.shape)*(image.max(1)/rng.uniform(30,200,len(image)))[:,None]
        pos[d]=estimates(image,psf,k,width,origin,r,n)
    result={}
    for d in [5,6]:
        valid=np.isfinite(pos[d][...,0])&np.isfinite(pos[3][...,0])
        ok=(np.sum(valid,axis=(2,3))>=8)&(np.sum(np.sum(valid,axis=3)>=3,axis=2)>=2)
        if d==6:delta=summarize(pos[6]-pos[3],6)
        else:delta=summarize(np.nanmedian(pos[5],axis=3)-np.nanmedian(pos[3],axis=3),5)
        delta[~ok]=np.nan
        result[d]=delta
    return result
randoms={'null':('null',0.,0.),'fixed':('fixed',1.65,0.),'rand':('random',1.65,0.),'small':('small',.5,0.),'medium':('medium',1.,0.),'half3':('half3',1.65,.5)}
def run():
    z=np.load('field.npz');assert ID not in z['keys']
    p=z['psf'].astype(float);truth=spline_filter(p)
    metadata=z['meta'];groups=np.digitize(metadata[:,7],[61000.,61200.])
    eligible={d:[metadata[(groups==j)&(metadata[:,8]==d)] for j in range(3)]for d in BANDS}
    mats=np.stack([WCS(fits.Header.fromstring(h.decode('ascii'))).pixel_scale_matrix*3600 for h in z['header']])
    assert np.all((np.linalg.norm(mats,axis=1)>5.7)&(np.linalg.norm(mats,axis=1)<6.6))
    results=[]
    def output(case,arr):
        for d,delta in arr.items():
            for j,m in enumerate(MODES):
                q=delta[j];good=np.isfinite(q).all(axis=1)
                results.append([case,d,m,len(q),sum(~good),*np.mean(tests(q),axis=0),np.nanmedian(q@U),np.nanmedian(np.linalg.norm(q,axis=1))])
    with ThreadPoolExecutor(3)as pool:
        for ii,case in enumerate(randoms):
            jobs=[pool.submit(batch,case,100*ii+i,eligible,p,truth,mats)for i in range(24)]
            a={d:np.concatenate([z.result()[d]for z in jobs],axis=1)for d in [5,6]}
            output(case,a)
            if case=='null':output('systematic',{d:q-.6*U for d,q in a.items()})
            print('finished',case,flush=True)
    write('images.csv','case detector method n missing fixed_flag radial_flag median_along median_radius',results)
if __name__=='__main__':run()
