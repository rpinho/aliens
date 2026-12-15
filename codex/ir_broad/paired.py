from continuum import *
def collect(hold):
    eligible=observations(hold);data=defaultdict(dict)
    catalog=json.loads(Path('files.json').read_text())+json.loads(Path('d6.json').read_text())
    with open('object.csv' if hold else 'field.csv')as f:
        for r in csv.DictReader(f):
            k=r['source'];d=int(r['detector']);assert (k==ID)==hold
            if k not in eligible or d not in (3,6):continue
            v=catalog[int(r['frame'])]
            key=(v['release'],v['obs_id'])
            data[k].setdefault(key,{})
            assert d not in data[k][key]
            data[k][key][d]=np.array([float(r[i])for i in ['mjd','wavelength','epsf','aperture']])
    result={}
    for k,a in data.items():
        q=np.array([[b[3],b[6]]for b in a.values()if len(b)==2 and abs(b[3][0]-b[6][0])<=1/86400])
        if len(q)<8 or sum(np.bincount([season(t)for t in q[:,0,0]])>=3)<2:continue
        result[k]=q
    return result
def value(q,injected=False,gray=False):
    f=q[:,:,2:]/bb(q[:,:,1],4500)[:,:,None]
    if injected:f=f*mix(800,.50)(None,q[:,:,1])[:,:,None]
    if gray:f=f*np.random.default_rng(7221).uniform(.2,2.5,(len(q),1,1))
    return np.median(f[:,1,:]/f[:,0,:],axis=0)
def evaluate_pairs(hold):
    refs=collect(False)
    objects=collect(True) if hold else refs
    stars=[];null=[];pos=[]
    for k,q in objects.items():
        if not .85<=obs_color(k)<=1.85:continue
        peers=neighbors(k,refs)
        if not peers:continue
        den=np.median([value(refs[u])for u in peers],axis=0)
        np.testing.assert_allclose(value(q),value(q,gray=True),rtol=1e-12,atol=1e-12)
        r=value(q)/den;null.append(r);pos.append(value(q,True)/den)
        stars.append([k,len(q),len(peers),max(abs(q[:,0,0]-q[:,1,0]))*86400,*r])
    if not stars:raise RuntimeError('paired coverage insufficient')
    tag='holdout' if hold else 'control'
    write(tag+'_pairs.csv','source pairs peers max_seconds epsf_D6_D3 aperture_D6_D3',stars)
    if hold:print(stars);return
    n=len(null);N=10000;rng=np.random.default_rng(738743)
    i=rng.integers(n,size=N);j=(i+rng.integers(1,n,size=N))%n
    a=np.array(null);b=np.array(pos);rows=[];passed=n>=30
    for m,label in enumerate(MODES):
        u=a[:,m];p90=np.quantile(abs(u-1),.9);fail=np.mean(u>1.35)
        rates=[np.mean(v>1.35) for v in [u[i],np.sqrt(u[i]*u[j]),u[i]**rng.choice([-1.,1.],N),b[i,m]]]
        passed &= fail<=.05 and p90<.20 and max(rates[:3])<.05 and rates[-1]>=.9
        rows.append([label,n,p90,fail,*rates])
    write('pair_gate.csv','mode stars p90 false_rate direct pairs scramble injected',rows)
    Path('paired.json').write_text(json.dumps({'open':bool(passed)})+'\n')
    print('paired',passed,rows)
    return passed
if __name__=='__main__':
    ok=evaluate_pairs(False)
    if sys.argv[1]=='open':
        if not ok:raise RuntimeError('pair check failed')
        evaluate_pairs(True)
