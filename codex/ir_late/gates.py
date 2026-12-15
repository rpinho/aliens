"""Empirical and image-level gates, never using a target centroid."""
from collections import defaultdict
import csv,json,sys
from pathlib import Path
import numpy as np
from measure import measurements,AX,CROSS,MOTION,pm,write,ID,YEAR,REF,X,Y
EARLY='2010-01';LATE='2024-01'
SPAN=np.linalg.norm(MOTION)*14
def calibration(with_target=False):
    frames=defaultdict(dict)
    for r in csv.DictReader(open('controls.csv')):
        assert r['source']!=ID
        frames[r['method'],r['frame']][r['source']]=r
    if with_target:
        for r in csv.DictReader(open('target.csv')):
            assert r['source']==ID
            frames[r['method'],r['frame']][ID]=r
    groups=defaultdict(list);fdata=[]
    for (method,i),rows in frames.items():
        stars=list(rows)
        obs=np.array([[float(rows[s]['east']),float(rows[s]['north'])] for s in stars])
        t=(float(rows[stars[0]]['mjd'])-REF)/YEAR
        resid=obs-pm(stars)*t
        bank=np.array([s!=ID for s in stars])
        for j,s in enumerate(stars):
            if with_target!=(s==ID):continue
            use=bank.copy();use[j]=False
            if use.sum()<8:continue
            bias=np.median(resid[use],axis=0)
            xy=obs[j]-bias
            r=rows[s]
            groups[method,s,r['visit']].append([t,*xy,*resid[j]-bias,int(r['orient']),use.sum()])
            fdata.append([method,s,i,r['visit'],t,*xy,*bias,use.sum(),r['peak_snr']])
    table=[];perstar=defaultdict(dict)
    for (method,s,visit),g in groups.items():
        if len(g)<3:continue
        arr=np.array(g)
        assert len(set(arr[:,5]))==1
        a=np.median(arr,axis=0)
        perstar[method,s][visit]=a
        table.append([method,s,visit,len(g),*a[:5],int(a[5]),a[6]])
    return perstar,table,fdata
def endpoint(epoch):
    e,l=epoch[EARLY],epoch[LATE]
    assert e[5]==l[5]
    return l[0]-e[0],l[1:3]-e[1:3],e[3:5],l[3:5]
def estimate(epoch):
    ar=np.array(list(epoch.values()))
    design=np.column_stack([np.ones(len(ar)),ar[:,5],ar[:,0]])
    if len(ar)<5 or np.linalg.matrix_rank(design)<3:return np.full(2,np.nan)
    return np.linalg.lstsq(design,ar[:,1:3],rcond=None)[0][2]
def images(masked=False):
    if masked:
        from measure import core
        archive=np.load("controls.npz",allow_pickle=False)
        assert ID not in archive["ids"]
        v=np.isfinite(archive["patches"])
        v=v[v[:,4:7,4:7].all(axis=(1,2))&(v[:,core].sum(axis=1)>=39)]
        maskrng=np.random.default_rng(87911)
    rng=np.random.default_rng(11813)
    counts=[]
    for speed in [1,.5]:
        n=5000
        anchor=rng.uniform(-.5,.5,(n,1,2))
        angle=rng.uniform(0,2*np.pi,(n,1));rot=np.stack([np.cos(angle),np.sin(angle)],axis=2)
        # Both endpoints refer to the same fixed Gaia reference position.
        truth=anchor+rot*np.array([-6,8])[None,:,None]*(speed*np.linalg.norm(MOTION)/2750)
        u=truth.reshape(-1,2)
        w=rng.uniform(.85,1.2,(2*n,1,1))
        peak=rng.uniform(28,140,(2*n,1,1))
        clean=peak*np.exp(-((X-u[:,0,None,None])**2+(Y-u[:,1,None,None])**2)/(2*w*w))
        stamps=clean+rng.normal(size=clean.shape)+35.
        if masked:stamps[~v[maskrng.integers(len(v),size=2*n)]]=np.nan
        gs,ms,_,_=measurements(stamps)
        for name,q in [('gauss',gs),('moment',ms)]:
            delta=(q.reshape(n,2,2)[:,1]-q.reshape(n,2,2)[:,0])*2750
            along=(delta*rot[:,0]).sum(1)
            hits=np.sum(along<.75*SPAN);miss=(~np.isfinite(along)).sum()
            ok=(n-hits-miss if speed==1 else hits)/n
            counts.append([name,speed,n,int(miss),int(hits),ok])
    return counts
def checks():
    stars,table,_=calibration()
    tests=images();masked=images(True)
    accepted={};control=[];random=[]
    for name in ('gauss','moment'):
        rows=[]
        for (method,s),epochs in stars.items():
            if method!=name or EARLY not in epochs or LATE not in epochs:continue
            years,xy,early,late=endpoint(epochs)
            pred=years*pm([s])[0]
            err=xy-pred
            along=err@AX
            rows.append([early@AX,late@AX,along])
            slope=estimate(epochs)-pm([s])[0]
            control.append([name,s,years,*err,along,err@CROSS,slope@AX,slope@CROSS,len(epochs)])
        if len(rows)<2:
            accepted[name]=False
            continue
        early,late,err=np.array(rows).T
        p90=np.quantile(abs(err),.90);false=np.mean(err<-.25*SPAN)
        passed=len(rows)>=15 and p90<200 and false<=.05
        rng=np.random.default_rng(26011)
        N=10000
        # Independent pairs sampled without self-pairing; residuals are in mas.
        a=rng.integers(len(err),size=N);b=(a+rng.integers(1,len(err),size=N))%len(err)
        for mode,speed,e in [('random_pair',1,late[b]-early[a]),('scramble',1,rng.choice(err,N)*rng.choice([-1,1],N)),('full',1,rng.choice(err,N)),('half',.5,rng.choice(err,N))]:
            hit=int(np.sum(e+speed*SPAN<.75*SPAN))
            passed &= hit/N<.01 if speed==1 else hit/N>=.95
            random.append([name,mode,N,hit,hit/N])
        for method,speed,n,miss,hits,ok in tests+masked:
            if method!=name:continue
            passed &= ok>=.95 and (speed<1 or hits/n<.01)
        accepted[name]=bool(passed)
        print(name,'n',len(err),'abs p90',round(p90,2),'mas observed false',false,'passes',accepted[name])
    write('control_endpoints.csv','method source years err_east err_north along across slope_along slope_across nvisits',control)
    write('control_visits.csv','method source visit n years east north residual_east residual_north orientation nref',table)
    write('mock_masked.csv','method speed n missing flagged_half correct_rate',masked)
    write('mock.csv','method speed n missing flagged_half correct_rate',tests)
    write('resampling.csv','method control draws flagged_half rate',random)
    return accepted
if __name__=='__main__':
    print(checks())
