from test import *
ml=Path(sys.argv[1])
z=standardized(np.stack([np.load(ml/'cache'/f'{72331+2*i}.npy')for i in range(6)]))
k,r,_=compact(ml)
pred=predict(k)[:6]
def pp(a,p,d):
    center=8192+np.rint(p).astype(int)
    return sum(a[np.arange(len(a))[:,None,None],np.arange(16)[None,:,None],center[:,:,None]+d+b] for b in (-1,0,1))
d=np.arange(-6048,6049)
v=pp(z,pred,d); row=v[:,:,6048]
print('largest row fraction',row.max()/row.sum(),'dominant scan',row.sum(1).max()/row.sum())
print('positive',int((row>0).sum()),row.size,'median',np.median(row))
print('clipped',measure(np.clip(z,-3,3),pred))
profile=v.sum((0,1))
print('full ge',int((profile>=row.sum()-1e-8).sum())-1,'best shifts',d[np.argsort(-profile)[:12]])
records={r['id']:r for r in json.loads((ml/'deliver/times.json').read_text())['data']}
def direction(r):
    ra,dec=np.deg2rad([r['ra'],r['decl']])
    return np.array([np.cos(ra)*np.cos(dec),np.sin(ra)*np.cos(dec),np.sin(dec)])
coords=direction(records[72343])
peaks=[]
for j in range(6):
    rec=records[72331+2*j]
    a,b,c,e=scan(z[j]);k0=int(np.rint(np.mean(pred[j])))
    mid=8192+k0;vv,bb,rr,tt=scan(z[j,:,mid-552:mid+552],1)
    peaks.append(k0+bb[0])
    print(j+27,rec['target'],round(np.rad2deg(np.arccos(coords@direction(rec))),3),measure(z[j:j+1],pred[j:j+1]),'pred',round(float(np.mean(pred[j])),2),'best',int(b[6]),float(c[6]),round(float(a[6]),2),'local',k0+int(bb[0]),float(rr[0]),round(float(vv[0]),2),'row extrema',int((row[j]>0).sum()),np.round(row[j].min(),2),np.round(row[j].max(),2))
rng=np.random.default_rng(2991)
perms=rng.uniform(size=(4096,6,16)).argsort(axis=-1)
t=8192+np.rint(pred).astype(int)[np.arange(6)[None,:,None],perms]
s=sum(z[np.arange(6)[None,:,None],np.arange(16)[None,None,:],t+i] for i in (-1,0,1)).sum(axis=(1,2))
print('shuffled ge',int((s>=row.sum()).sum()),4096)
co=np.polyfit(T[:6],peaks,1)
print('early linear fit',co,'Hz/s',co[0]*DF,'early residual',peaks-np.polyval(co,T[:6]),'training residual',k-np.polyval(co,ON))
for i in range(6):
    keep=np.arange(6)!=i
    print('removed scan',27+i,measure(z[keep],pred[keep]))
print('early-only center residual Hz',np.round(DF*(k-np.polyval(co,ON)),3).tolist())
