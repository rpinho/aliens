import json,hashlib
from pathlib import Path
import numpy as np
from scipy.stats import theilslopes
Y=np.load('early.npz',allow_pickle=False)['y'].reshape(96,-1)
ref=json.load(open('results.json'));r=ref['results'][0];top=r['top'][0]
assert r['place']==1 and r['restricted']==top and min(t['held']for t in r['holdout'])>0
v=top['v'];F=1724970630.
rows=json.load(open('headers.json'))
def times(row):
 h=row['header'];return (h['tstart']-57543)*86400+h['tsamp']*(np.arange(16)+.5)
def channel(row):
 h=row['header'];return h['fch1']*1e6+h['foff']*1e6*(70992297+np.arange(-8192,8192))
f=channel(rows[0]);df=f[8193]-f[8192];t=np.concatenate([times(r)for r in rows])
def index(t):
 predicted=F+top['delta_hz']+v*(t-8647)
 return np.array([int(np.argmin(abs(f-q))) for q in predicted])
ix=index(t)
def robust(Y):
 y=Y.astype(float)
 m=np.pad(y,((0,0),(1,1)),mode='wrap')
 power=np.lib.stride_tricks.sliding_window_view(m,3,axis=1).sum(axis=2)
 q=np.median(power,axis=1,keepdims=True)
 return np.clip((power-q)/(1.4826*np.median(abs(power-q),axis=1,keepdims=True)),-4,4)
z=robust(Y);u=np.arange(96)
actual=z[u,ix];assert abs(actual.sum()/np.sqrt(96)-top['score'])<1e-8
peak=2048+Y[:,2048:14337].argmax(axis=1)
hit=abs(peak-ix)<=2
diagnostic=dict(all_raw_peaks=int(hit.sum()),raw_by_scan=hit.reshape(-1,16).sum(1).tolist(),positive=int((actual>0).sum()),clip=int((actual>=4).sum()))
if hit.sum()>=48:
 fit=theilslopes(f[peak]-F,t-8647,method='joint')
 diagnostic.update(raw_slope=float(fit.slope),raw_delta_hz=float(fit.intercept))
rng=np.random.default_rng(4326)
for key,p in [('all',rng.random((4096,96)).argsort(1)),('within',(rng.random((4096,6,16)).argsort(2)+16*np.arange(6)[None,:,None]).reshape(-1,96))]:
 x=z[p,ix].sum(1)/np.sqrt(96)
 diagnostic.update({key+'_ties':int((x>=top['score']).sum()),key+'_max':float(max(x))})
Y=np.load('held.npy',allow_pickle=False);hdr=json.load(open('held.json'))
assert hashlib.sha256(Y.tobytes()).hexdigest()==hdr['sha']
assert hdr['header']['source_name']=='HIP62207' and np.array_equal(channel(hdr),f)
t=times(hdr);assert abs((hdr['header']['tstart']-57543)*86400-8647)<.01
ix=index(t);z=robust(Y)[np.arange(16),ix]
peak=2048+Y[:,2048:14337].argmax(axis=1)
diagnostic.update(held_score=float(z.sum()/4),held_positive=int((z>0).sum()),held_raw=int((abs(peak-ix)<=2).sum()),held_offsets=(peak-ix).tolist())
print(diagnostic)
json.dump(diagnostic,open('audit.json','w'),indent=1)
def vector(h):
 r,d=np.deg2rad([h['src_raj']*15,h['src_dej']]);return np.r_[np.cos(r)*np.cos(d),np.sin(r)*np.cos(d),np.sin(d)]
a=vector(hdr['header']);b=np.stack([vector(row['header'])for row in rows])
print('header pointing separation degrees',np.rad2deg(np.arccos(b@a)))
assert min(np.rad2deg(np.arccos(b@a)))>1.
manifest=Path('urls.txt').read_text().splitlines()
assert len(manifest)==7
for i,(line,d) in enumerate(zip(manifest,rows+[hdr])):
 id,url=line.split()
 assert int(id)==d['id'] and url.endswith(f"_{d['header']['source_name']}_{27+i:04d}.gpuspec.0000.h5")
