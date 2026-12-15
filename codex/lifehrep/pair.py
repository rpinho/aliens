from phot import *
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
                row=[x[0],y[0],y[1]/x[1],y[2]/x[2],x[3],y[3],s,x[4],abs(x[4]-y[4])*86400,x[2],y[2]]
                dlist[d-1].append(row)
        data=[np.array(z)for z in dlist]
        if any(len(z)<8 or sum(np.bincount(z[:,6].astype(int))>=3)<2 or np.median(z[:,4:6],axis=0).min()<12 for z in data):continue
        out[k]=data
        for i,z in enumerate(data):
            log.append([k,i+1,i+4,len(z),*np.bincount(z[:,6].astype(int),minlength=4)[1:4],z[:,7].min(),z[:,7].max(),z[:,8].max(),*np.median(z[:,[0,1,4,5]],axis=0)])
    write(source+'_pairs.csv','source blue red pairs season1 season2 season3 first_mjd last_mjd max_delta_s median_blue_um median_red_um snr_blue snr_red',log)
    return out
