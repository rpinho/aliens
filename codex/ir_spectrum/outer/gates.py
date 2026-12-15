from phot import *
from collections import defaultdict
def read(path):
    with open(path) as f:return list(csv.DictReader(f))
def season(t):return 1 if t<61000 else (2 if t<61200 else 3)
def assess(hold=False):
    field=read('field.csv')
    assert all(r['source'] in REF and r['source']!=ID for r in field)
    obj=read('object.csv') if hold else []
    assert all(r['source']==ID for r in obj)
    data=defaultdict(dict);levels=defaultdict(list)
    for r in field+obj:
        key=r['mode'],r['source'];size=float(r['amplitude'])*(float(r['wavelength'])/4.7)**2
        data[r['mode'],r['frame']][r['source']]=np.array([float(r['east']),float(r['north']),size,float(r['mjd']),float(r['wavelength']),float(r['peak_snr'])])
        levels[key].append(size)
    norm={k:np.median(v) for k,v in levels.items()}
    grouped=defaultdict(list);tab=[]
    for (m,i),rows in data.items():
        for k,v in rows.items():
            if (k==ID)!=hold:continue
            refs=[kk for kk in rows if kk!=ID and kk!=k]
            if len(refs)<10:continue
            diff=v[:2]-np.median([rows[u][:2] for u in refs],axis=0)
            color=(v[2]/norm[m,k])/np.median([rows[u][2]/norm[m,u] for u in refs])
            t,lam,snr=v[3:]
            scale=S*((t-57388.5)/365.25+5.79)
            result=[i,t,season(t),lam,*diff,diff@U,diff@V,diff@U/scale,color,snr,len(refs)]
            grouped[m,k].append(result);tab.append([m,k,*result])
    stats=[];seasons=[]
    for (m,k),vals in grouped.items():
        a=np.array(vals,float)
        groups=[a[a[:,2]==g] for g in sorted(set(a[:,2])) if sum(a[:,2]==g)>=4]
        if len(a)<16 or len(groups)<2 or np.median(a[:,10])<12:continue
        def summary(a):
            blue=a[(a[:,3]>=4.43)&(a[:,3]<=4.66),9];red=a[(a[:,3]>=4.75)&(a[:,3]<=4.99),9]
            ratio=np.median(red)/np.median(blue) if min(len(red),len(blue))>=4 and m=='epsf' else np.nan
            return [len(a),*np.median(a[:,4:9],axis=0),np.median(a[:,10]),len(blue),len(red),ratio]
        s=summary(a)
        s[1:6]=np.median([np.median(g[:,4:9],axis=0) for g in groups],axis=0).tolist()
        stats.append([m,k,*s])
        for group in sorted(set(a[:,2])):seasons.append([m,k,int(group),*summary(a[a[:,2]==group])])
    prefix='holdout' if hold else 'control'
    write(prefix+'_measurements.csv','mode source frame mjd season wavelength east north along across fractional_shift relative_signal peak_snr nref',tab)
    header='n east north along across fractional_shift peak_snr nblue nred ratio'
    write(prefix+'_summary.csv','mode source '+header,stats)
    write(prefix+'_seasons.csv','mode source season '+header,seasons)
    return stats
def certify():
    stats=assess(False)
    passed=[];test=[];color=[]
    for m in ['epsf','gaussian']:
        rows=[r for r in stats if r[0]==m]
        if len(rows)<2:continue
        v=np.array([r[3:] for r in rows],float)
        along=v[:,2];proj=v[:,4];n=len(proj)
        p90=np.quantile(abs(along),.9)
        rate=np.mean(proj<-.25)
        ok=n>=12 and p90<.40 and rate<=.05
        rng=np.random.default_rng(19441);N=10000
        x=rng.integers(n,size=N);y=(x+rng.integers(1,n,size=N))%n
        for key,value in [('full',proj[x]),('scramble',proj[x]*rng.choice([-1,1],N)),('pairs',.5*(proj[x]+proj[y])),('half',proj[x]-.50)]:
            hit=np.mean(value<-.25)
            test.append([m,key,n,p90,rate,hit])
            ok &= hit>=.9 if key=='half' else hit<.05
        im=[r for r in read('injections.csv') if r['mode']==m and r['random_angle']=='0' and float(r['sep']) in [0,1.65]]
        assert len(im)==3
        for r in im:
            ok &= int(r['n'])>=3000 and (float(r['flag_rate'])<.05 if float(r['sep'])==0 else float(r['flag_rate'])>=.9)
        if ok:passed.append(m)
        if m=='epsf':
            f=v[:,-1];f=f[np.isfinite(f)];nc=len(f)
            if nc:
                error=np.quantile(abs(f-1),.9);fail=np.mean(f>1.18);sensitivity=np.mean(rng.choice(f,N)*1.35>1.18)
                color.append([nc,error,fail,sensitivity])
                if ok and nc>=10 and error<.15 and fail<=.1 and sensitivity>=.90:passed.append('color')
    write('gate.csv','mode family stars p90_along false_rate resampled_flag_rate',test)
    write('color_gate.csv','stars deviation90 above_threshold injected_recovery',color)
    Path('decision.json').write_text(json.dumps(passed)+'\n')
    print('gates',passed)
    return passed
if __name__=='__main__':
    if sys.argv[1]=='field':
        if len(sys.argv)>2:cut(Path(sys.argv[2]),False,False)
        measure(False,['epsf','gaussian'])
        from simulate import run
        run()
    passed=certify()
    if sys.argv[1]=='open':
        if 'color' not in passed:passed=[s for s in passed if s!='epsf']
        if not passed:raise RuntimeError('gates failed')
        if len(sys.argv)>2:cut(Path(sys.argv[2]),True,True)
        measure(True,[m for m in passed if m!='color'])
        if 'epsf' in passed and 'color' not in passed:raise RuntimeError('color withheld; redact flux before summary')
        results=assess(True)
        for row in results:
            if row[0]=='epsf' and not np.isfinite(row[-1]):raise RuntimeError('target color coverage insufficient')
        if not results:raise RuntimeError('target quality insufficient')
        print(results)
