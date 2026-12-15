from phot import *
from scipy.ndimage import map_coordinates,spline_filter
from concurrent.futures import ThreadPoolExecutor
def images(case,seed,psf,width,truth):
    rng=np.random.default_rng(seed)
    frac,sep,rand=case
    rows=[]
    for chunk in range(12):
        n=250;vis=24
        k=rng.integers(len(psf),size=n*vis)
        theta=rng.uniform(0,2*np.pi,n).repeat(vis)+np.tile(np.repeat([0,np.pi,0],8),n)
        phase=rng.uniform(-.5,.5,(n*vis,2))
        axis=np.column_stack([np.cos(theta),np.sin(theta)])
        star=phase+axis*(1.04/6.15)
        if rand==2:star0=star.copy();star=star-axis*.50/6.15
        else:star0=star
        if rand==1:
            angles=theta+rng.uniform(-np.pi,np.pi,n).repeat(vis)
            offset=np.column_stack([np.cos(angles),np.sin(angles)])
        else:offset=axis
        bg=star-offset*(sep/6.15)
        def render(pos):
            # Cubic subpixel rendering is deliberately different from the fit.
            z=np.broadcast_to(k[:,None],(len(k),len(x)))
            yy=16+5*(y-pos[:,1,None])
            xx=16+5*(x-pos[:,0,None])
            return 25*map_coordinates(truth,[z,yy,xx],order=3,prefilter=False,mode='constant')
        z=render(star)*(1-frac)+frac*render(bg)
        z+=rng.normal(size=z.shape)*(z.max(1)/rng.uniform(12,80,len(z)))[:,None]
        for method in ('epsf','gaussian'):
            q=fit(z,np.ones_like(z,bool),psf,k,width[k],method)
            dr=(q[:,:2]-star0)*6.15
            dr[~np.isfinite(q[:,2])]=np.nan
            along=np.sum(dr*axis,axis=1).reshape(n,vis)
            sub=along.reshape(n,3,8)
            result=np.nanmedian(sub,axis=2)
            result[np.isfinite(sub).sum(axis=2)<4]=np.nan
            estimate=np.nanmedian(result,axis=1)
            estimate[np.isfinite(result).sum(axis=1)<2]=np.nan
            estimate[np.sum(np.isfinite(along),axis=1)<16]=np.nan
            rows.append((method,estimate))
    results=[]
    for method in ['epsf','gaussian']:
        a=np.concatenate([v for k,v in rows if k==method])
        results.append([method,frac,sep,int(rand),len(a),np.sum(~np.isfinite(a)),np.nanmedian(a),np.mean(a<-.25*1.65)])
    return results
def run():
    z=np.load('field.npz',allow_pickle=False);assert ID not in z['keys']
    psf=z['psf'].astype(float)
    widths=np.full(len(psf),np.nan)
    for m in z['meta']:widths[int(m[5])]=m[6]
    assert np.isfinite(widths).all() and len(widths)>1
    truth=spline_filter(psf)
    cases=[(0.,0.,False),(.5,1.65,False),(1.,1.65,False),(.5,.5,False),(.5,1.65,True),(0.,0.,2)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs=[pool.submit(images,case,11371+i,psf,widths,truth) for i,case in enumerate(cases)]
        out=[r for j in jobs for r in j.result()]
    write('injections.csv','mode fraction sep random_angle n failures projected_median flag_rate',out)
    return out
if __name__=='__main__':print(run())
