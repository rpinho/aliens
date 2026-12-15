from gates import *
def scan(a,blocks=13):
    assert a.ndim==2 and len(a)==16
    # Compare each offset at each legal channel. Center the full scan array.
    p=np.arange(-512*blocks,512*blocks)+a.shape[1]//2
    assert p[0]>15 and p[-1]+15<a.shape[1]
    dt=np.arange(-15,16,2)*17.986224128/2
    best=np.full(blocks,-np.inf)
    arg=np.zeros(blocks,dtype=int)
    rate=np.zeros(blocks,dtype=float)
    ties=np.zeros(blocks,dtype=int)
    for s in range(-30,31):
        fwd=np.rint((s/100)*dt/DF).astype(int)
        y=np.zeros(len(p),dtype=float)
        for segment,delta in zip(a,fwd):
            y+=segment[p[0]+delta:p[-1]+1+delta]
        val=(y/4).reshape(blocks,-1);peak=val.max(axis=1)
        mask=peak>best
        ties[mask]=0
        ties+=np.sum(val==np.maximum(best,peak)[:,None],axis=1)
        best[mask]=peak[mask];arg[mask]=val.argmax(axis=1)[mask]-512
        rate[mask]=s/100
    return best,arg,rate,ties
def calibrate():
    # A single batch evaluates 2048 micro-windows simultaneously using grouped blocks.
    rng=np.random.default_rng(172)
    n=2048
    a=rng.standard_normal((16,n*1024+80),dtype=np.float32)
    k=rng.integers(25,998,size=n)
    k0=np.arange(n)*1024+40+k
    r=rng.integers(-30,31,size=n)/100
    dt=np.arange(-15,16,2)*17.986224128/2
    off=np.rint(r[:,None]*dt/DF).astype(int)
    null=scan(a,n)[0]
    for j in range(16):a[j,k0+off[:,j]]+=6
    val,arg,rate,ties=scan(a,n)
    for j in range(16):
        a[j,k0+off[:,j]]-=6
        a[j,np.arange(n)*1024+40+rng.integers(25,998,n)]+=6
    scramble=scan(a,n)[0]
    print('2048 injected, wide random noise, row scramble, correct peak, wrong frequency',int((val>10).sum()),int((null>10).sum()),int((scramble>10).sum()),int((arg==k-512).sum()),int((abs(arg+512-k)>5).sum()))
    assert (val>10).all() and (null<10).all() and (scramble<10).all() and (arg==k-512).all()
def standardized(y):
    z=y.astype(float)
    z-=np.median(z,axis=-1,keepdims=True)
    m=np.median(abs(z),axis=-1,keepdims=True)
    assert np.isfinite(z).all() and m.min()>0
    return z/m/1.4826022185
def measure(z,p):
    if not valid(p):return None
    # Independent row sums using a sliding window over three neighbors.
    centers=8192+np.rint(p).astype(int)
    v=np.lib.stride_tricks.sliding_window_view(z,3,axis=-1)
    counts=np.zeros((len(z),len(D)))
    for i in range(len(z)):
        for j in range(16):
            counts[i]+=v[i,j,centers[i,j]+D-1].sum(axis=-1)
    vals=np.vstack([counts,counts.sum(axis=0)])
    diffs=vals-np.median(vals[:,1:],axis=1,keepdims=True)
    mad=np.median(abs(diffs[:,1:]),axis=1)
    assert mad.min()>0
    s=diffs[:,0]/(mad*1.4826022185)
    ge=int((vals[-1,1:]>=vals[-1,0]).sum())
    yes=bool(s[-1]>4 and ge<=.005*(len(D)-1) and np.sum(s[:-1]>0)>=np.ceil(2*len(z)/3))
    return round(float(s[-1]),5),ge,yes
def check(ml,full=False):
    k,r,perturb=compact(ml)
    pred=predict(k)
    for label,idx in SEQ.items():
        if label!='early' and not full:continue
        if not all((ml/'cache'/f'{72331+2*i}.json').exists() for i in idx): continue
        a=[]
        for i in idx:
            base=ml/'cache'/str(72331+2*i)
            meta=json.loads(base.with_suffix('.json').read_text());header=meta['header']
            assert abs((header['tstart']-57543)*86400-8647-T[i])<.001
            dat=np.load(base.with_suffix('.npy'),allow_pickle=False)
            assert dat.shape==(16,16384)
            import hashlib
            assert hashlib.sha256(dat.tobytes()).hexdigest()==meta['sha']
            a.append(dat)
        z=standardized(np.stack(a))
        result=measure(z,pred[idx])
        print(label,'preliminary compact forecast',result)
        sims=[measure(z,p[idx]) for p in predict(perturb)]
        print('perturbation score range, count passing nominal threshold',min(sims)[0],max(sims)[0],sum(q[2] for q in sims))
    if full:
        import csv
        z=standardized(np.load(ml/'deliver/window.npz',allow_pickle=False)['y'])
        scans=[scan(z[i]) for i in TRAIN]
        powers,bins,rates,ties=[np.stack(c) for c in zip(*scans)]
        ok=bool(peak_gate(powers) and gate(bins[:,6],rates[:,6]))
        decision=json.load(open(ml/'deliver/decision.json'))
        assert ok==decision['training_pass']
        print('Training gate',ok,'peaks',bins[:,6],'ties',ties[:,6])
        raw=[q for q in csv.DictReader(open(ml/'deliver/tests.csv')) if q['model']=='linear']
        for name,idx in SEQ.items():
            ans=measure(z[idx],predict(bins[:,6])[idx])
            row=next(q for q in raw if q['sequence']==name)
            assert ans==(float(row['score']),int(row['ge']),bool(int(row['score_gate_only'])))
            print(name,ans,'effective gate',ok and ans[2])
if __name__=='__main__':
    controls();calibrate();check(Path(sys.argv[1]),'--full' in sys.argv)
