from position import *
def gate():
    data=evaluate(False)
    rng=np.random.default_rng(178501);N=10000
    background=[];sensitivity=[];passed=[]
    for (d,m),r in data.items():
        n=len(r);i=rng.integers(n,size=N);j=(i+rng.integers(1,n,size=N))%n
        a=r[i];ang=rng.uniform(0,2*np.pi,N)
        direction=np.stack([np.cos(ang),np.sin(ang)],axis=-1)
        p90=np.quantile(np.linalg.norm(r,axis=1),.90)
        ok=n>=30 and p90<.35
        for case,v in [('observed',r),('direct',a),('scrambled',a*rng.choice([-1.,1.],(N,1))),('mean_pairs',.5*(a+r[j]))]:
            f=tests(v).mean(axis=0)
            background.append([d,m,n,p90,case,len(v),*f])
            ok &= max(f)<=.05 if case=='observed' else max(f)<.05
        for sep in [.10,.25,.50,.75,1.,1.65,2.5,3.]:
            for f3 in [0.,.25,.50,.80]:
                diff=sep*F[d]*(1-f3)
                fixed=tests(a-diff*U).mean(axis=0);random=tests(a+direction*diff).mean(axis=0)
                sensitivity.append([d,m,sep,f3,diff,N,*fixed,*random])
                if sep==1.65 and f3==0:ok &= min(*fixed,random[1])>=.9
        rows={r['case']:r for r in load('images.csv') if int(r['detector'])==d and r['method']==m}
        for case in ['null','fixed','rand']:
            q=rows[case];rates=[float(q[k]) for k in ['fixed_flag','radial_flag']]
            ok &= int(q['n'])>=3000 and int(q['missing'])==0
            if case=='null':ok &= max(rates)<.05
            if case=='fixed':ok &= min(rates)>=.9
            if case=='rand':ok &= rates[1]>=.9
        if ok:passed.append((d,m))
    write('gates.csv','detector method stars p90_radius case n fixed_flag radial_flag',background)
    write('sensitivity.csv','detector method sep f3 displacement n fixed_along fixed_radius random_along random_radius',sensitivity)
    if {r[0]for r in passed}!={5,6}:passed=[]
    Path('decision.json').write_text(json.dumps(passed)+'\n')
    print('passed',passed)
    return passed
if __name__=='__main__':
    hold=sys.argv[1]=='open'
    if not hold:
        if len(sys.argv)>2:cut(Path(sys.argv[2]),Path(sys.argv[3]),False,False)
        measure_positions(False,None)
    passed=gate()
    if hold:
        if not passed:raise RuntimeError('closed')
        if len(sys.argv)>2:cut(Path(sys.argv[2]),Path(sys.argv[3]),True,True)
        measure_positions(True,passed)
        evaluate(True,passed)
