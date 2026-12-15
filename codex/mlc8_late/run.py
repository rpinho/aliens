from core import *
def load(cache,i):
    p=cache/str(72331+2*i)
    m=json.loads(p.with_suffix('.json').read_text());h=m['header']
    assert m['id']==72331+2*i and abs((h['tstart']-57543)*86400-T[i])<.001
    assert abs(h['foff']*1e6-DF)<1e-10 and h['tsamp']==DT and h['fch1']==1926.26953125
    assert (h['source_name']=='HIP62207')==(i in [6,8,10])
    a=np.load(p.with_suffix('.npy'),allow_pickle=False)
    assert a.shape==(16,16384) and a.min()>0
    assert hashlib.sha256(a.tobytes()).hexdigest()==m['sha']
    ra,de=np.deg2rad([h['src_raj']*15,h['src_dej']])
    return norm(a.astype(float)),h['source_name'],np.array([np.cos(ra)*np.cos(de),np.sin(ra)*np.cos(de),np.sin(de)])
def strongest(z):
    n=z.shape[-1]//2; piv=n+np.arange(-512,512)
    drifts=np.arange(-30,31)/100
    dm=np.rint(drifts[:,None]*X/DF).astype(int)
    v=sum(z[j,piv[None,:]+dm[:,j,None]] for j in range(16))/4
    a,b=np.unravel_index(np.argmax(v),v.shape)
    return int(b-512),float(drifts[a]),round(float(v[a,b]),5)
def run(cache):
    c0=load(cache,6)[2]
    for idx,bins in ((range(6),EARLY),([6,8,10],ON)):
        for j,k in zip(idx,bins):
            b=strongest(load(cache,j)[0])
            assert b[0]==k
            print('fit checked',j+27,*b)
    forecasts=tracks()
    print('distinct row supports',int((abs(forecasts[0][0]-forecasts[1][0])>2).sum()))
    missing=[i+27 for i in range(12,18) if not (cache/f'{72331+2*i}.json').exists()]
    if missing:
        print('Pending',missing)
        return
    a=[]
    for i in range(12,18):
        z,target,xyz=load(cache,i)
        a.append(z)
        sep=np.rad2deg(np.arccos(np.clip(c0@xyz,-1,1)))
        b=strongest(z)
        print('late',i+27,target,round(float(sep),3),*b,'anchor differences',[round(float(b[0]-p[2][i-12]),3)for p in forecasts])
    z=np.array(a)
    out=[assess(z,x[0])for x in forecasts]
    print(json.dumps(dict(early=out[0],compact=out[1],prefer_early=compare(*out),prefer_compact=compare(*out[::-1])),indent=2))
if __name__=='__main__':
    assert __debug__
    run(Path(sys.argv[1]))
