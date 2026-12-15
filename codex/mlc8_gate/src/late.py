from on import *
def evaluate(z,p):
    if not valid(p):return None
    central=measure(z,p)
    clipped=measure(np.clip(z,-3,3),p)
    centers=8192+np.rint(p).astype(int)
    target=sum(z[np.arange(6)[:,None],np.arange(16),centers+j]for j in (-1,0,1)).sum(axis=1)
    drop=np.argmax(target); keep=np.arange(6)!=drop
    no=measure(z[keep],p[keep])
    rng=np.random.default_rng(908)
    idx=rng.random((4096,6,16)).argsort(axis=-1)
    k=centers[np.arange(6)[None,:,None],idx]
    sums=sum(z[np.arange(6)[None,:,None],np.arange(16)[None,None,:],k+j] for j in (-1,0,1)).sum(axis=(1,2))
    beats=int(np.sum(sums>=target.sum()))
    yes=central[2] and central[1]==0 and clipped[0]>4 and beats<=20
    return central,clipped,int(39+drop),no,beats,yes
def diagnostic(ml):
    result=wide(ml)
    if not result:return
    ok,b=result
    k,r,_=compact(ml)
    print('compact vs wide',k.tolist(),b.tolist())
    early=np.array([101,85,68,51,35,19])
    forecasts={'compact':predict(k),'wide':predict(b),'early':np.polyval(np.polyfit(T[:6],early,1),X)}
    for name,ii in SEQ.items():
        scans=[read(ml,i) for i in ii]
        if any(z is None for z in scans):
            print(name,'missing',[int(27+i) for i,v in zip(ii,scans)if v is None])
            continue
        z=np.stack(scans)
        for label,p in forecasts.items():
            print(name,label,measure(z,p[ii]))
            if name=='late':print('late diagnostics',label,evaluate(z,p[ii]))
        if name=='late':
            h0=json.loads((ml/'cache/72343.json').read_text())['header']
            def point(h):
                a,d=np.deg2rad([h['src_raj']*15,h['src_dej']])
                return np.array([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)])
            for i,a in zip(ii,z):
                h=json.loads((ml/'cache'/f'{72331+2*i}.json').read_text())['header']
                sep=np.rad2deg(np.arccos(np.clip(point(h)@point(h0),-1,1)))
                power,bin0,slope,ties=scan(a)
                print('late scan',27+i,h['source_name'],round(sep,3),bin0[6],slope[6],power[6],ties[6], 'offset',bin0[6]-forecasts['wide'][i].mean())
if __name__=='__main__':diagnostic(Path(sys.argv[1]))
