from phot import *
from collections import defaultdict
MODES=['epsf','aperture']
BANDS=[3,4,5,6]
def bb(w,t):
    return np.asarray(w,dtype=float)**(-3)/np.expm1(14387.76877/np.asarray(w)/t)
def season(t):
    return 1 if t<61000 else 2 if t<61200 else 3
def observations(target):
    result=defaultdict(lambda:defaultdict(list))
    with open(('object' if target else 'field')+'.csv') as f:
        for r in csv.DictReader(f):
            k=r['source'];assert (k==ID)==target
            values=[float(r[v]) for v in ['wavelength','epsf','aperture','peak_snr']]
            result[k][int(r['detector'])].append([*values,season(float(r['mjd']))])
    out={}
    for k,d in result.items():
        if len(d)!=4:continue
        a={j:np.array(v) for j,v in d.items()}
        if any(len(z)<8 or np.median(z[:,3])<12 or sum(np.bincount(z[:,4].astype(int))>=3)<2 for z in a.values()):continue
        out[k]=a
    return out
def obs_color(k):return float(G[k]['bp_rp'])
def coords(k):
    g=float(G[k]['phot_g_mean_mag'])
    return np.array([obs_color(k)/.18,g/2,(g+5*np.log10(float(G[k]['parallax']))-10)/3])
def neighbors(k,refs,simple=False):
    choices=sorted(u for u in refs if u!=k and u!=ID)
    assert k not in choices
    delta=np.array([coords(i) for i in choices])-coords(k)
    ids=np.argsort(abs(delta[:,0]) if simple else np.linalg.norm(delta,axis=1),kind='stable')[:12]
    if len(ids)<8 or sum(abs(delta[ids,0])<=.30/.18)<6:return []
    return [choices[i] for i in ids]
def reduce_star(a,temp=4500,group=0,action=None):
    band=[]
    for b in BANDS:
        z=a[b]
        if group:
            z=z[z[:,4]==group]
            if len(z)<3:return None
        w=z[:,0]
        f=z[:,1:3]/bb(w,temp)[:,None]
        if action is not None:f=f*action(b,w)[:,None]
        band.append(np.median(f,axis=0))
    band=np.array(band).T
    return band[:,1:]/band[:,:1]
def score(x):return (x[...,2]>1.35)&(x[...,1]>1.18)
def evaluate(hold):
    refs=observations(False)
    assert ID not in refs
    objects=observations(True) if hold else refs
    models=[];matched=[];coverage=[];out={};denom={}
    for temp,group,simple in [(4500,0,False),(4000,0,False),(5000,0,False),(4500,0,True),*( (4500,g,False) for g in [1,2,3])]:
        norm={k:reduce_star(a,temp,group) for k,a in refs.items()}
        norm={k:v for k,v in norm.items() if v is not None}
        main=temp==4500 and not group and not simple
        for k,a in objects.items():
            if not .85<=obs_color(k)<=1.85:continue
            own=reduce_star(a,temp,group)
            if own is None:continue
            peers=neighbors(k,norm,simple)
            if not peers:continue
            level=np.median([norm[j] for j in peers],axis=0)
            relative=own/level
            if main:
                out[k]=relative;denom[k]=level
                for u in peers:matched.append([k,u,obs_color(u)-obs_color(k),*((coords(u)[1:]-coords(k)[1:])*[2,3])])
                for b,z in sorted(a.items()):coverage.append([k,b,len(z),np.median(z[:,3]),*np.quantile(z[:,0],[0,.5,1])])
            for j,m in enumerate(MODES):
                models.append([k,m,temp,group,int(simple),len(peers),*relative[j],int(score(relative[j]))])
    tag='holdout' if hold else 'control'
    write(tag+'_neighbors.csv','source peer delta_bp_rp delta_G delta_MG',matched)
    write(tag+'_photometry.csv','source mode normalization_K season color_only peers D4_D3 D5_D3 D6_D3 positive',models)
    write(tag+'_coverage.csv','source detector n median_peak_snr min_um median_um max_um',coverage)
    if not out:raise RuntimeError('insufficient coverage in primary comparison')
    if hold:
        assert list(out)==[ID]
        decision=bool(score(out[ID]).all())
        Path('result.json').write_text(json.dumps({'positive_both':decision})+'\n')
        print('holdout',out[ID],decision)
    return refs,out,denom
def mix(temp,fraction):
    ratio=fraction/(1-fraction)
    return lambda b,w: 1+ratio*(bb(w,temp)/bb(4.70,temp))/(bb(w,4500)/bb(4.70,4500))
def dustscreen(t,av,power):
    return lambda b,w: (bb(w,t)/bb(w,4500))*10**(-.4*av*(w/.55)**(-power))
def stress(refs,out,denom):
    keys=list(out);r=np.stack(list(out.values()))
    n=len(keys);N=10000
    rng=np.random.default_rng(850967)
    i=rng.integers(n,size=N);j=(i+rng.integers(1,n,size=N))%n
    rows=[];passed=True
    def summarize(name,a):
        nonlocal passed
        pos=score(a)
        for m,label in enumerate(MODES+['both']):
            frac=np.mean(pos[:,m]) if m<2 else np.mean(pos.all(axis=1))
            rows.append([name,label,len(pos),frac,*(np.median(a[:,m],axis=0) if m<2 else [np.nan]*3)])
            if name in ('direct','scramble','pairs'):passed &= frac<.05
            if name=='mix_800_0.50':passed &= frac>=.90
    summarize('direct',r[i])
    summarize('scramble',r[i]**rng.choice([-1.,1.],(N,1,3)))
    summarize('pairs',np.sqrt(r[i]*r[j]))
    for name,action in [
        *((f'mix_{t}_{f:.2f}',mix(t,f)) for t in [450,600,800,1000,1200,1600] for f in [.25,.50]),
        *((f'screen_{t}_{av}_{p}',dustscreen(t,av,p)) for t in [4000,4500,5000] for av in [0,1,3,6,10] for p in [1.3,2.0]),
        ('depressed_D3',lambda b,w:np.full(len(w),.70 if b==3 else 1.)),
        ('boost_D6',lambda b,w:np.full(len(w),2. if b==6 else 1.))]:
        v=np.array([reduce_star(refs[k],action=action)/denom[k] for k in keys])
        summarize(name,v[i])
    gates=[]
    for m,label in enumerate(MODES):
        error=np.quantile(abs(r[:,m,2]-1),.90)
        fp=np.mean(score(r[:,m]))
        gates.append([label,n,fp,error])
        passed &= n>=30 and error<.20 and fp<=.05
    write('gate.csv','mode eligible_controls observed_rate p90_abs_D6_D3',gates)
    write('stress.csv','case mode draws rate median_D4_D3 median_D5_D3 median_D6_D3',rows)
    Path('decision.json').write_text(json.dumps({'open':bool(passed)})+'\n')
    print(gates,'open',passed)
    return bool(passed)
if __name__=='__main__':
    hold=sys.argv[1]=='open'
    if hold:
        assert json.loads(Path('decision.json').read_text())['open']
        assert json.loads(Path('render.json').read_text())['open']
        assert stress(*evaluate(False))
    if len(sys.argv)>2:cut(Path(sys.argv[2]),Path(sys.argv[3]),hold,hold)
    measure(hold,hold)
    a=evaluate(hold)
    if not hold:stress(*a)
