from injection import *
from collections import defaultdict
def coords(k):
    g=float(G[k]['phot_g_mean_mag'])
    return np.array([float(G[k]['bp_rp'])/.18,g/2,(g+5*np.log10(float(G[k]['parallax']))-10)/3])
def peers(k,keys):
    pool=sorted(j for j in keys if j!=k and j!=ID)
    distances=np.array([coords(j)-coords(k) for j in pool])
    ids=np.argsort(np.linalg.norm(distances,axis=1),kind='stable')[:12]
    if len(ids)<8 or sum(abs(distances[ids,0])*.18<=.3)<6:return []
    return [pool[i] for i in ids]
def load(path): 
    with open(path)as h:return list(csv.DictReader(h))
def measure_positions(hold,allowed):
    if hold and not allowed:raise RuntimeError('closed')
    tag='object' if hold else 'field'
    z=np.load(tag+'.npz',allow_pickle=False)
    ids=z['keys'];psf=z['psf'];header=z['header']
    assert list(ids)==([ID] if hold else REF)
    ok,m,snr,sky=quality(z['stamps'],z['flags'],z['errors'])
    stamps=z['stamps'][ok,2:7,2:7].reshape(ok.sum(),25).astype(float)-sky[ok,None]
    meta=z['meta'][ok];frames=meta[:,0].astype(int);keys=ids[meta[:,1].astype(int)]
    seasons=np.digitize(meta[:,7],[61000.,61200.])+1
    fitsall=np.stack([fit(stamps,m[ok],psf,meta[:,5].astype(int),meta[:,6],mode)for mode in MODES])
    usable=np.isfinite(fitsall).all(axis=(0,2))&(stamps.sum(axis=1)>0)
    coverage=defaultdict(lambda:defaultdict(list))
    for i in np.where(usable)[0]:
        coverage[keys[i]][int(meta[i,8])].append([seasons[i],snr[ok][i]])
    eligible=[]
    for k,bands in coverage.items():
        if len(bands)!=4:continue
        batches=[np.array(v) for v in bands.values()]
        if all(len(q)>=8 and np.median(q[:,1])>=12 and sum(np.bincount(q[:,0].astype(int))>=3)>=2 for q in batches):eligible.append(k)
    accepted=usable&np.isin(keys,eligible)&np.isin(meta[:,8],BANDS)
    loc=positions(keys);pm=speed(keys)
    out=[]
    for i in sorted(set(frames[accepted])):
        select=np.where((frames==i)&accepted)[0]
        d=int(meta[select[0],8])
        wcs=WCS(fits.Header.fromstring(header[i].decode('ascii')))
        for j,mode in enumerate(MODES):
            if hold and not any((a==d or d==3)and b==mode for a,b in allowed):continue
            xy=wcs.all_pix2world(meta[select,2:4]+fitsall[j,select,:2],0)
            residual=(xy-loc[select])*3600
            residual[:,0]*=np.cos(np.deg2rad(loc[select,1]))
            residual-=pm[select]*(meta[select,7:8]-57388.5)/365.25
            for k,v in zip(select,residual):
                out.append([keys[k],d,mode,int(i),meta[k,7],seasons[k],snr[ok][k],*v])
    write(tag+'_positions.csv','source detector method frame mjd season peak_snr east north',out)
def frame_residuals(hold):
    rows=load('field_positions.csv')
    assert all(r['source']!=ID for r in rows)
    others=load('object_positions.csv') if hold else []
    assert all(r['source']==ID for r in others)
    catalog=json.loads(Path('files.json').read_text())+json.loads(Path('d6.json').read_text())
    frame=defaultdict(dict);groups=defaultdict(lambda:defaultdict(dict))
    def pos(r):return np.array([float(r['east']),float(r['north'])])
    for r in rows:frame[r['method'],int(r['frame'])][r['source']]=pos(r)
    for r in (others if hold else rows):
        k=r['source'];i=int(r['frame']);mode=r['method'];det=int(r['detector'])
        refs=[v for kk,v in frame[mode,i].items()if kk!=k and kk!=ID]
        if len(refs)<10:continue
        info=catalog[i];key=(info['release'],info['obs_id'])
        v=pos(r)-np.median(refs,axis=0)
        groups[k,mode][det][key]=np.array([*v,float(r['mjd']),int(r['season'])])
    return groups
def pairs(group,d):
    if min(len(group[d]),len(group[3]))<8:return None
    seasons=[];all6=[]
    if d==6:
        q=[]
        for key,r in group[6].items():
            if key not in group[3]:continue
            b=group[3][key]
            if abs(r[2]-b[2])>1/86400:continue
            q.append([*(r[:2]-b[:2]),r[2],r[3]])
        if len(q)<8:return None
        v=np.array(q)
        for s in [1,2,3]:
            if sum(v[:,3]==s)>=3:seasons.append([s,*np.median(v[v[:,3]==s,:3],axis=0)])
        measurement=np.median(v[:,:3],axis=0)
        count=[len(v),len(v)]
    else:
        a=np.array(list(group[5].values()));b=np.array(list(group[3].values()))
        for s in [1,2,3]:
            u=a[a[:,3]==s];v=b[b[:,3]==s]
            if min(len(u),len(v))<3:continue
            seasons.append([s,*(np.median(u[:,:2],axis=0)-np.median(v[:,:2],axis=0)),np.median(u[:,2])])
        if len(seasons)<2:return None
        measurement=np.median(np.array(seasons)[:,1:],axis=0)
        count=[len(b),len(a)]
    if len(seasons)<2:return None
    return measurement,count,seasons
def evaluate(hold=False,allowed=None):
    field=frame_residuals(False)
    objects=frame_residuals(True) if hold else field
    stats=[];seasons=[];peerlist=[];data={}
    for d in [5,6]:
        for m in MODES:
            if hold and (d,m) not in allowed:continue
            ref={k:pairs(g,d)for (k,mode),g in field.items()if mode==m}
            ref={k:v[0][:2]for k,v in ref.items()if v is not None}
            vector=[]
            for (k,mode),g in objects.items():
                if mode!=m or not .85<=float(G[k]['bp_rp'])<=1.85:continue
                own=pairs(g,d)
                if own is None:continue
                peers0=peers(k,ref)
                if not peers0:continue
                center=np.median([ref[u]for u in peers0],axis=0)
                measure,count,sub=own
                delta=measure[:2]-center
                vector.append(delta)
                expected=-S*((measure[2]-57388.5)/365.25+5.79)*F[d]
                stats.append([k,d,m,*count,len(peers0),*measure[:2],*center,*delta,delta@U,delta@V,np.linalg.norm(delta),expected,*tests(delta).astype(int)])
                for u in peers0:peerlist.append([k,d,m,u])
                for season,x0,y0,t in sub:
                    v=np.array([x0,y0])-center
                    seasons.append([k,d,m,int(season),*v,v@U,np.linalg.norm(v)])
            data[d,m]=np.array(vector)
    tag='holdout' if hold else 'control'
    write(tag+'_stats.csv','source detector method n3 nred npeer field_e field_n peer_e peer_n east north along across radius expected_along fixed_flag radial_flag',stats)
    write(tag+'_seasons.csv','source detector method season east north along radius',seasons)
    write(tag+'_peers.csv','source detector method peer',peerlist)
    if hold and not all(len(data[b]) for b in allowed):raise RuntimeError('target coverage insufficient')
    return data
