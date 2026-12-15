"""Frozen validation using disjoint stars. Does not import prior target measurements."""
from measure import *
from gates import images
from collections import defaultdict
from itertools import combinations
from functools import lru_cache
old=set(G)
fresh={r['source_id']:r for r in csv.DictReader(open('validation_gaia.csv'))}
assert ID not in fresh and len(fresh)==1013
assert old-{ID}<=set(fresh)
def isolate(rec):
    p=np.array([[float(r['ra']),float(r['dec'])] for r in rec.values()])
    out=[]
    for j,(k,r) in enumerate(rec.items()):
        if k in old and k!=ID:continue
        if not 10<=float(r['phot_g_mean_mag'])<=15.5:continue
        if np.hypot(float(r['pmra']),float(r['pmdec']))>200:continue
        offsets=(p-p[j])*[np.cos(np.deg2rad(p[j,1])),1]*3600
        if np.sum(np.linalg.norm(offsets,axis=1)<10)>1:continue
        out.append(k)
    return out
eligible=isolate({**fresh,ID:G[ID]})
selected=sorted(set(eligible)-{ID})
assert set(selected).isdisjoint(old)
G.update({k:fresh[k] for k in selected})
passed={}
def check_target():
    if ID not in eligible or not any(passed.values()):raise RuntimeError('TARGET CLOSED')
def trend(method,a):
    t=a[:,0];orient=a[:,3]
    if method=='gauss':
        X=np.column_stack([np.ones(len(t)),orient,t])
        assert np.linalg.matrix_rank(X)==3
        return np.linalg.lstsq(X,a[:,1:3],rcond=None)[0][-1]
    slopes=[(a[j,1:3]-a[i,1:3])/(t[j]-t[i]) for i,j in combinations(range(len(a)),2)
        if abs(t[j]-t[i])>=5 and orient[j]==orient[i]]
    return np.median(slopes,axis=0) if slopes else None
def reduce_series(target):
    bins=defaultdict(dict)
    if target:check_target()
    for file in (['validation.csv','target.csv'] if target else ['validation.csv']):
        for r in csv.DictReader(open(file)):
            assert (r['source']==ID if file=='target.csv' else r['source'] in selected)
            if float(r['peak_snr'])>=15:bins[r['method'],r['frame']][r['source']]=r
    months=defaultdict(list);sky=defaultdict(list)
    for (m,i),rows in bins.items():
        refs=[k for k in rows if k!=ID]
        if len(refs)<8:continue
        if target and ID not in rows:continue
        t=(float(rows[refs[0]]['mjd'])-REF)/YEAR
        coords=lambda k:np.array([float(rows[k][a]) for a in ('east','north')])
        noise=np.array([coords(k) for k in refs])-pm(refs)*t
        for j,k in enumerate([ID] if target else refs):
            use=np.arange(len(refs))!=(-1 if target else j)
            if use.sum()<8:continue
            r=rows[k];corrected=coords(k)-np.median(noise[use],axis=0)
            months[m,k,r['visit']].append([t,*corrected,int(r['orient']),int(use.sum())])
            sky[m,k].append(float(r['peak_snr']))
    series=defaultdict(dict)
    for (m,k,v),obs in months.items():
        if len(obs)<2 or len(set(x[3] for x in obs))!=1:continue
        series[m,k][v]=[*np.median(obs,axis=0),len(obs)]
    seen=[];results=[]
    for (m,k),vs in series.items():
        a=np.array([vs[v] for v in sorted(vs)])
        quality=np.median(sky[m,k])
        if quality<25 or len(vs)<6 or sum(v>='2021-01' for v in vs)<3:continue
        if not all(any(v.startswith(yr) for v in vs) for yr in ['2010','2014']):continue
        if np.ptp(a[:,0])<12.5 or np.ptp(a[:,3])!=2:continue
        fit=trend(m,a)
        if fit is None:continue
        for v in sorted(vs):
            seen.append([m,k,v,*vs[v]])
        expected=pm([k])[0]
        noise=fit-expected
        shifted=a.copy()
        shifted[:,1:3]-=.5*MOTION*a[:,0,None]
        assert np.max(abs(trend(m,shifted)-fit+.5*MOTION))<1e-7
        shifted[:,1:3]+=np.array([125,-101])*a[:,3,None]
        assert np.max(abs(trend(m,shifted)-fit+.5*MOTION))<1e-7
        results.append([m,k,len(a),int(a[:,-1].sum()),np.ptp(a[:,0]),quality,*fit,fit@AX,fit@CROSS,noise@AX,noise@CROSS])
    base='holdout' if target else 'validation'
    write(base+'_stars.csv','method source visits frames years peak_snr east north along across diff_along diff_across',results)
    write(base+'_months.csv','method source month yr2016 east north orient references n',seen)
    return results
def certify():
    global passed
    results=reduce_series(False)
    tests=images()+images(True)
    scores=[];sims=[]
    for method in ['gauss','moment']:
        err=np.array([r[-2] for r in results if r[0]==method]);n=len(err)
        if n<2:
            passed[method]=False;continue
        rate=np.linalg.norm(MOTION)
        p90=np.quantile(abs(err),.9)
        observed=np.sum(err<-.25*rate)
        passed[method]=bool(n>=20 and p90<15 and observed/n<=.05)
        rng=np.random.default_rng(80371);N=10000
        x=rng.integers(n,size=N);y=(x+rng.integers(1,n,size=N))%n
        for name,speed,shift in [('full',1,rng.choice(err,N)),('scramble',1,rng.choice(err,N)*rng.choice([-1,1],N)),('pair',1,(err[x]+err[y])/2),('half',.5,rng.choice(err,N))]:
            hits=int(np.sum(speed*rate+shift<.75*rate))
            sims.append([method,name,N,hits,hits/N])
            passed[method] &= hits/N<.01 if speed==1 else hits/N>=.95
        for label,speed,nmock,missing,hits,acc in tests:
            if method==label:passed[method]&=bool(acc>=.95 and (speed<1 or hits/nmock<.01))
        scores.append([method,len(selected),n,np.median(err),np.median(abs(err)),p90,np.max(abs(err)),observed,int(passed[method])])
    write('validation_gates.csv','method selected eligible signed_median abs_median abs90 abs_max false_half passed',scores)
    write('validation_mocks.csv','method family n flags_half fraction',sims)
    print('Independent controls',scores)
if __name__=='__main__':
    assert __debug__
    mode=sys.argv[1]
    if mode=='controls':
        if len(sys.argv)>2:cut(Path(sys.argv[2]),False,sys.modules[__name__])
        reduce(False,sys.modules[__name__])
    certify()
    if mode=='open':
        check_target()
        if len(sys.argv)>2:cut(Path(sys.argv[2]),True,sys.modules[__name__])
        reduce(True,sys.modules[__name__])
        print(reduce_series(True))
