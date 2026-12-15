from spectrum import *
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
def read(path):
    with open(path)as f:return list(csv.DictReader(f))
def inputs(hold):
    source='object' if hold else 'field'
    a=json.loads(Path('files.json').read_text())
    b=json.loads(Path('longer.json').read_text())+[dict(r,d=6)for r in json.loads(Path('d6.json').read_text())]
    assert len(a)==59 and len(b)==144
    grouped=defaultdict(lambda:defaultdict(dict));log=[]
    for p,info in [(source+'.csv',a),('long_'+source+'.csv',b)]:
        for r in read(p):
            k=r['source'];assert (k==ID)==hold
            if not hold and not .85<=float(G[k]['bp_rp'])<=1.85:continue
            j=int(r['frame']);f=info[j];d=int(r['detector']);assert f['d']==d
            key=f['release'],f['obs_id']
            assert d not in grouped[k][key]
            grouped[k][key][d]=np.array([float(r[n])for n in ['wavelength','epsf','aperture','peak_snr','mjd']])
    out={}
    for k,v in grouped.items():
        dlist=[[],[],[]]
        for key,exps in v.items():
            for d in [1,2,3]:
                if d not in exps or d+3 not in exps:continue
                x=exps[d];y=exps[d+3]
                if abs(x[4]-y[4])*86400>1:continue
                s=1 if x[4]<61000 else 2 if x[4]<61200 else 3
                row=[x[0],y[0],y[1]/x[1],y[2]/x[2],x[3],y[3],s,x[4],abs(x[4]-y[4])*86400]
                dlist[d-1].append(row)
        data=[np.array(z)for z in dlist]
        if any(len(z)<8 or sum(np.bincount(z[:,6].astype(int))>=3)<2 or np.median(z[:,4:6],axis=0).min()<12 for z in data):continue
        out[k]=data
        for i,z in enumerate(data):
            log.append([k,i+1,i+4,len(z),*np.bincount(z[:,6].astype(int),minlength=4)[1:4],z[:,7].min(),z[:,7].max(),z[:,8].max(),*np.median(z[:,[0,1,4,5]],axis=0)])
    write(source+'_pairs.csv','source blue red pairs season1 season2 season3 first_mjd last_mjd max_delta_s median_blue_um median_red_um snr_blue snr_red',log)
    return out
def compute(item):
    k,data,m=item
    u=evaluate(data,m);v=evaluate(data,m,injected=True)
    return [k,m,*u,*v]
def controls():
    refs=inputs(False)
    for m in MODE:library(m)
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(compute,[(k,d,m)for k,d in refs.items()for m in MODE]))
    write('residuals.csv','source method log41 log52 log63 injected41 injected52 injected63',rows)
def gate():
    q=read('residuals.csv')
    assert all(v['source']!=ID for v in q)
    passed=[];results=[]
    for mode in MODE:
        use=[v for v in q if v['method']==mode]
        r=np.array([[float(v[name+d])for name in ['log','injected']for d in ['41','52','63']]for v in use])
        a=r[:,:3];n=len(r);N=10000
        rng=np.random.default_rng(517462)
        i=rng.integers(n,size=N);j=(i+rng.integers(1,n,size=N))%n
        ok=n>=30
        for name,x in [('observed',a),('direct',a[i]),('scramble_bound',a[i]*rng.choice([-1.,1.],(N,3))),('pairs_bound',.5*(a[i]+a[j])),('injected',r[i,3:])]:
            score=np.exp(abs(x).max(axis=1));rate=np.mean(score>1.25)
            results.append([mode,name,n,len(x),rate,*np.quantile(score,[.5,.9,1.])])
            ok &= rate>=.90 if name=='injected'else rate<=.05 if name=='observed'else rate<.05
        tests={v['case']:v for v in read('synthetic.csv')if v['method']==mode}
        ok &= int(tests['null']['n'])>=3000 and int(tests['extra_800_2.0']['n'])>=3000
        ok &= float(tests['null']['flagged'])<.05 and float(tests['extra_800_2.0']['flagged'])>=.90
        if ok:passed.append(mode)
    Path('decision.json').write_text(json.dumps(passed)+'\n')
    write('gates.csv','method case nstars draws fraction median p90 maximum',results)
    print('passing',passed)
    return passed
def holdout(passed):
    if not passed:raise RuntimeError('holdout closed')
    eligible=inputs(True)
    if ID not in eligible:raise RuntimeError('target fails eligibility')
    a=eligible[ID]
    rows=[]
    for mode in passed:
        for s in [0,1,2,3]:
            g=a if s==0 else [v[v[:,6]==s]for v in a]
            if min(map(len,g))<3:continue
            best,trim,individual,number=evaluate(g,mode,details=True)
            rows.append([mode,s,*[len(v)for v in g],np.exp(abs(best).max()),np.exp(abs(trim).max()),number,*np.exp(best),*np.exp(individual)])
    write('target.csv','method season pairs41 pairs52 pairs63 factor limited_factor n_compatible residual41 residual52 residual63 alone41 alone52 alone63',rows)
if __name__=='__main__':
    if sys.argv[1]=='field':
        if len(sys.argv)>2:cut(Path(sys.argv[2]),None,False,False)
        measure(False,False)
        controls()
    passed=gate()
    if sys.argv[1]=='open':
        if not passed:raise RuntimeError('closed')
        if len(sys.argv)>2:cut(Path(sys.argv[2]),None,True,True)
        measure(True,True)
        holdout(passed)
