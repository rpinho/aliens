from core import *
# Check synthetic flux ratios with independent trapezoids, interpolation, and leave-one-out gates.
from scipy.interpolate import interp1d
import json
def validate():
 sol=read('modern');hist=read('neowise')
 A={r['source']:r for r in read('matches')}
 out=[]
 for b in [1,2]:
  w,r,_=np.loadtxt(f'W{b}.txt').T;u=r/w
  for mode in modes:
   f={}
   for q in read('field')+read('object'):
    if q['detector']=='3' or float(q['peak_snr'])<15 or q['source']not in A:continue
    f.setdefault(q['source'],[]).append((float(q['wavelength']),float(q[mode])))
   eligible={}
   for k,pairs in f.items():
    x,y=np.array(sorted(pairs)).T
    ok=x[(x>=2.65)&(x<=3.95)]if b==1 else x[(x>=3.95)&(x<=5.07)]
    if len(ok)<6 or ok[0]>[2.95,4.25][b-1]or ok[-1]<[3.60,4.80][b-1]:continue
    z=interp1d(np.log(x),np.log(y),kind='linear')
    obs=np.exp(z(np.log(np.clip(w,x.min(),x.max()))))
    eligible[k]=np.trapezoid(obs*u,w)/np.trapezoid(u,w)
   actual=eligible.pop(ID);control=np.median([v*10**(.4*float(A[k][f'w{b}'])) for k,v in eligible.items()])
   assert len(eligible)==[282,122][b-1]
   for vid,key in [(10,'j2019'),(20,'j2024')]:
    ref=next(float(r[f'W{b}'])for r in hist if int(r['vid'])==vid)
    V=actual/control/(ref/[309.54,171.787][b-1])
    series=[r for r in sol if r['group']=='all' and r['slope']=='0'and r['mode']==mode and r['method']=='interp'and int(r['b'])==b]
    if b==2 and mode=='aperture':assert not series;continue
    assert len(series)==1 and abs(float(series[0][key])-V)<1.e-8
    out.append(dict(b=b,mode=mode,n=len(eligible),epoch=key,ratio=V))
 write('check',out)
 for filename in ['gate','plate_gate']:
  for r in read(filename):
   if r['passed']=='1':assert float(r['null'])<.05 and int(r['fp'])/int(r['n'])<.05 and int(r['n'])>=30
 assert len(json.loads(Path('images.json').read_text()))==80
 assert len(np.load('stamps.npz')['pix'])==10269
 assert len(read('neowise'))==20 and len(read('visits'))==17
 assert len(read('clean'))>42 and all(r['n']=='3'for r in read('clean')if r['vid']=='16'and r['group']=='clear')
 assert len(read('tails'))==7
def ratios():
 # Fixed January 2014 peg. Same subset for calibration of later WISE and modern values.
 P=read('bins_field')+read('bins_object');S=read('standards')
 out=[];rng=np.random.default_rng(34321)
 for b in ['1','2']:
  for p in ['sum','gauss']:
   months={d:{r['source']:float(r['flux'])for r in P if r['b']==b and r['month']==d and r['method']==p and r['clear']=='0'}for d in ['2014-01','2019-01','2024-01']}
   for m in modes:
    modern={r['source']:float(r['pred'])for r in S if r['b']==b and r['mode']==m and r['slope']=='0'and r['method']=='poly'}
    k=next(float(r['raw'])for r in read('modern')if r['b']==b and r['slope']=='0'and r['group']=='all'and r['mode']==m and r['method']=='poly')
    shared=sorted(set(modern).intersection(*(set(q) for q in months.values())))
    base=months['2014-01']
    norm=lambda tab:np.array([tab[x]/base[x]for x in shared])
    mcal=np.median(norm(modern));yp=k/base[ID]/mcal
    for date in ['2019-01','2024-01']:
     past=months[date];t=norm(past)
     wp=past[ID]/base[ID]/np.median(t)
     r=norm(modern);d=r/t
     z=d/np.array([np.median(np.delete(r,i))/np.median(np.delete(t,i))for i in range(len(r))])
     q=z[rng.integers(len(z),size=65536)]
     n=(q>1.15).mean();inj=(q*1.25>1.15).mean()
     good=len(r)>=30 and n<.05 and inj>=.85 and (z>1.15).mean()<.05
     out.append(dict(b=b,plate=p,mode=m,date=date,n=len(r),null=n,inj=inj,passed=int(good),oldrel=wp,newrel=yp,ratio=yp/wp if good else ''))
 write('peg',out)
if __name__=='__main__':validate();ratios()
