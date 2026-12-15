import numpy as np,json,re,sys,csv,datetime as dt
from pathlib import Path
df=-2.7939677238464355
def active(s):
 return '\\includegraphics' in re.split(r'(?<!\\)%',s)[0]
def provenance(base):
 rng=np.random.default_rng(807)
 for i in range(2048):
  stem=' '*int(rng.integers(0,12));line=r'\includegraphics[width=4]{example}'
  assert active(stem+line+'%') and not active(stem+'%'+line)
  assert active(stem+'\\%'+line)
 s=json.load(open('inventory.json'))
 lit=[r for r in csv.DictReader(open(base/'literature.csv'))if r['cand_id'].startswith('F22-')]
 rows=[]
 for k,line in s['examples'].items():
  name=line.split('{')[-1].split('}')[0]
  _,t,_,d,_,f=name.split('_')
  r,=[x for x in lit if t==x['target'] and float(d)==float(x['drift_pub_hz_s']) and float(f.split('.png')[0])==float(x['f_pub_mhz'])]
  assert active(line)==(name in s['members'])
  rows.append((k,r['cand_id'],active(line)))
 assert sum(x[-1] for x in rows)==s['journal_panels']==4
 assert [x[1]for x in rows if not x[-1]]==['F22-04']
 tab=s['target'];p=json.load(open(base/'records/530888.json'))
 time=dt.datetime(1858,11,17)+dt.timedelta(days=p['mjd'])
 assert p['target']==tab[0] and time.strftime('%m/%d/%Y %H:%M')==dt.datetime.strptime(tab[6],'%m/%d/%Y %H:%M').strftime('%m/%d/%Y %H:%M')
 assert abs(float(tab[2])*15-p['ra'])<.001 and abs(float(tab[3])-p['decl'])<.001
 print(rows,time)
def grid(t):
 start=np.arange(-35,36)
 slopes=np.r_[-20:-11,12:21]*.005
 j=np.rint(t[None,:,:]*slopes[:,None,None]/df).astype(int)
 return j,start,slopes
def search(x,g):
 j,start,slopes=g
 a=np.clip(x,-5,5);a=(a[...,:-2]+a[...,1:-1]+a[...,2:])/3
 index=a.shape[-1]//2+j[:,None]+start[None,:,None,None]
 assert index.min()>=0 and index.max()<a.shape[-1]
 v=np.zeros((len(a),len(slopes),len(start)))
 for m in [0,2,4]:
  for n in range(16):v+=a[:,m,n,index[:,:,m,n]]
 slope,i=np.unravel_index(v.reshape(len(x),-1).argmax(1),v.shape[1:])
 chosen=index[slope,i]
 b=np.take_along_axis(a,chosen[...,None],-1)[...,0].mean(-1)
 assert np.max(abs(b[:,::2].mean(1)-v.max((1,2))/48))<1e-9
 on=b[:,::2].mean(1)>.75
 return on & (b[:,1::2].min(1)>.45),on,b,slopes[slope],start[i]
def control():
 t=322*np.arange(6)[:,None]+18.253611008*(np.arange(16)+.5)
 rng=np.random.default_rng(5661);g=grid(t)
 p=np.zeros(4,int)
 for i in range(64):
  v=rng.uniform(.06,.1,(32,1,1))*rng.choice([-1,1],(32,1,1))
  pos=rng.uniform(-35,35,(32,1,1))+t*v/df
  x=rng.normal(size=(32,6,16,245))
  a=x+3*np.exp(-.5*((np.arange(-122,123)-pos[...,None])/1.5)**2)
  off=a.copy();off[:,1::2]=x[:,1::2]
  for k,z in enumerate((a,x,off,rng.permuted(a,axis=3))):
   p[k]+=search(z,g)[0].sum()
 print(p)
 assert p[0]>=1946 and max(p[1:])<=20
 return p.tolist()
def main(base):
 provenance(base)
 out={'controls':control()}
 s=[r for r in csv.DictReader(open(base/'spans.csv'))if r['case']=='F22-04']
 t=np.array([float(r['tstart'])for r in s])
 assert all((r['target']=='TIC459942762')==(i%2==0)for i,r in enumerate(s))
 g=grid((t-t[0])[:,None]*86400+18.253611008*(np.arange(16)+.5))
 data=np.load(base/'windows.npz')
 a=10*np.log10(np.stack([data['F22-04_'+r['scan']]for r in s]).astype(float))
 a=a-np.median(a,axis=-1,keepdims=True)
 z=a/(1.4826*np.median(abs(a),axis=-1,keepdims=True))
 offsets=np.r_[0,np.random.default_rng(894).choice(np.r_[-1910:-250,251:1911],2048,replace=False)]
 parts=[search(z[:,:,2048+r[:,None]+np.arange(-122,123)].transpose(2,0,1,3),g)for r in np.array_split(offsets,65)]
 ok,on,v,m,d=[np.concatenate(group)for group in zip(*parts)]
 ranks=np.sum(v[1:]>=v[:1],axis=0)
 out.update(dict(on=bool(on[0]),both=bool(ok[0]),per=v[0].round(5).tolist(),slope=float(m[0]),offset=int(d[0]),nullPass=int(ok[1:].sum()),nullOn=int(on[1:].sum()),equalOrAbove=ranks.tolist()))
 print(out);Path('results.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':main(Path(sys.argv[1])if len(sys.argv)>1 else Path('../radio_recovery'))
