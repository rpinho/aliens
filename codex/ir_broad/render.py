from continuum import *
from scipy.ndimage import map_coordinates,spline_filter
from concurrent.futures import ThreadPoolExecutor
def simulate(det,seed,meta,psf,truth):
    rng=np.random.default_rng(seed)
    count=250;vis=8;n=count*vis
    eligible=meta[meta[:,8]==det]
    assert len(eligible)>0
    results=[]
    for i in range(12):
        a=eligible[rng.integers(len(eligible),size=n)]
        k=a[:,5].astype(int);width=a[:,6];w=a[:,4]
        def directions():
            theta=rng.uniform(-np.pi,np.pi,n)
            return np.column_stack([np.cos(theta),np.sin(theta)])
        origin=rng.uniform(-.5,.5,(n,2))+1.05/6.15*directions()
        def scene(pos):
            dx=16+5*(x-pos[:,0,None]);dy=16+5*(y-pos[:,1,None])
            return 25*map_coordinates(truth,[np.broadcast_to(k[:,None],dx.shape),dy,dx],order=3,prefilter=False,mode='constant')
        star=scene(origin)
        offset=scene(origin+1.65/6.15*directions())
        excess=(mix(800,.5)(det,w)-1)[:,None]
        def estimate(image):
            noisy=image+rng.normal(size=image.shape)*(image.max(1)/rng.uniform(20,100,n))[:,None]
            q=fit(noisy,np.ones_like(noisy,bool),psf,k,width,'epsf')
            amp=np.stack((q[:,2],noisy.sum(1)),axis=1)
            # The stellar spectral scale cancels against per-observation normalization.
            return np.median(amp.reshape(count,vis,2),axis=1)
        results.append(np.stack([estimate(star),estimate(star),estimate(star*(1+excess)),estimate(star+offset*excess)]))
    return np.concatenate(results,axis=1)
def render():
    z=np.load('field.npz');assert ID not in z['keys']
    meta=z['meta'];psf=z['psf'].astype(float)
    truth=spline_filter(psf)
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs=[pool.submit(simulate,d,19341+d,meta,psf,truth) for d in BANDS]
        values=np.stack([f.result() for f in jobs],axis=-1)
    ratio=values[:,:,:,1:]/values[:,:,:,:1]
    rel=ratio[1:]/np.median(ratio[0],axis=0)
    rows=[];passed=True
    for i,label in enumerate(['null','excess','offset']):
        positive=score(rel[i])
        for j,name in enumerate(MODES+['both']):
            rate=np.mean(positive[:,j]) if j<2 else np.mean(positive.all(axis=1))
            row=rel[i,:,j] if j<2 else np.full((len(positive),3),np.nan)
            rows.append([label,name,len(positive),rate,*np.median(row,axis=0)])
            if i==0:passed &= rate<.05
            if i==1:passed &= rate>=.9
    passed &= np.isfinite(values).all()
    write('render.csv','case estimator n rate D4_D3 D5_D3 D6_D3',rows)
    Path('render.json').write_text(json.dumps({'open':bool(passed)})+'\n')
    print('renderer',passed)
if __name__=='__main__':render()
