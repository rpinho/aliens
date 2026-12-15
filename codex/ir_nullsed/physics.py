from models import *
def thermal(idx,obs,meas):
    s,_,_=library('ck');stars,ir,ie=idx
    star70=s[:,np.argmin(abs(W-4.70))]
    pre=[]
    for d in range(3,7):
        w=obs[d][:,0]
        i=np.searchsorted(W,w)-1
        t=(w-W[i])/(W[i+1]-W[i])
        raw=(s[:,i]*(1-t)+s[:,i+1]*t)/star70[:,None]
        dim=10**(-.4*factors(w,True)[ir,ie])/bb(w,4500)
        pre.append((raw[stars],w,dim))
    table=[]
    for temp in [450,600,800,1000,1200,1600]:
        for strength in [.5,1.,2.,3.,5.]:
            vals=np.array([np.median((raw+strength*bb(w,temp)/bb(4.7,temp))*dim,axis=1)for raw,w,dim in pre]).T
            rel=vals[:,1:]/vals[:,:1]
            table.append([temp,strength,int((abs(np.log(rel/meas)).max(axis=1)<=np.log(1.25)).any())])
    write('toy_mixtures.csv','template_K added_over_stellar_at_4p7 feasible',table)
def fit(hold):
    if hold and not permitted('single'):raise RuntimeError('closed')
    objects=observations(hold)
    summary=[];anchors=[];eligible={}
    for k,a in objects.items():
        match0=match(k,'twomass')
        if match0 is None:continue
        anchor=np.array([float(G[k]['bp_rp']),float(match0['j_m'])-float(match0['k_m'])])
        anchors.append([k,match0['designation'],match0['sep'],*anchor,match0['j_m'],match0['h_m'],match0['k_m'],match0['j_cmsig'],match0['h_cmsig'],match0['k_cmsig']])
        for mode in ['ck','planck']:
            meas=measured(a,mode)
            for scenario in (['anchors','extended','optical','no_anchors','unrestricted']if hold else ['anchors']):
                idx=subset(mode,anchor,scenario);n=len(idx[0])
                if n==0:continue
                predictions0=predictions(mode,idx,a)
                top=predictions0.max(axis=0)
                ratio=meas/top
                metric=np.exp(abs(np.log(meas/predictions0)).max(axis=1).min())
                summary.append([k,mode,scenario,n,*meas,*top,*ratio,metric,int(positive(ratio))])
                if scenario=='anchors':
                    eligible[k,mode]=[a,top,ratio]
                    if hold and mode=='ck':thermal(idx,a,meas)
    tag='holdout' if hold else 'field'
    write(tag+'_anchors.csv','source designation sep bp_rp j_k J H Ks J_err H_err Ks_err',anchors)
    write(tag+'_single.csv','source model scenario gridpoints D4 D5 D6 upper4 upper5 upper6 over4 over5 over6 best_factor flag',summary)
    print(tag,'observed',len(objects),'2MASS',len(anchors),'eligible',len(eligible))
    if hold and len(eligible)!=2:raise RuntimeError('incomplete primary tests')
    return eligible
def verify():
    eligible=fit(False);ok=True;stats=[]
    for mode in ['ck','planck']:
        items=[v for (k,m),v in eligible.items() if m==mode]
        r=np.array([v[2]for v in items]);n=len(r)
        rng=np.random.default_rng(70816);N=10000
        i=rng.integers(n,size=N);j=(i+rng.integers(1,n,size=N))%n
        mid=np.median(np.log(r),axis=0)
        for name,y in [('observed',r),('direct',r[i]),('pairs',np.sqrt(r[i]*r[j])),('scramble',np.exp(mid+(np.log(r[i])-mid)*rng.choice([-1.,1.],size=(N,3))))]:
            rate=positive(y).mean()
            ok &= n>=30 and (rate<=.05 if name=='observed' else rate<.05)
            stats.append([mode,name,n,len(y),rate,*np.median(y,axis=0)])
        for t,f in [(t,f)for t in [450,600,800,1000,1200,1600]for f in [.5,1,2]]+[(0,.70),(0,.40)]:
            q=np.array([measured(a,mode,(t,f))/top for a,top,_ in items])[i]
            rate=positive(q).mean()
            if t==800 and f==2:ok &= rate>=.9
            stats.append([mode,f'model_{t}_{f}',n,N,rate,*np.median(q,axis=0)])
    write('single_gate.csv','method case stars n positive median_over4 median_over5 median_over6',stats)
    Path('single.json').write_text(json.dumps({'open':bool(ok)})+'\n')
    print('single gate',ok)
if __name__=='__main__':
    if sys.argv[1]=='field':verify()
    if sys.argv[1]=='open':fit(True)
