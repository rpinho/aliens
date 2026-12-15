from core import *
def clean(r,policy):
 if not (float(r['qual_frame'])>=5 and float(r['qi_fact'])>=.5 and float(r['saa_sep'])>5 and r['ph_qual']=='AA' and r['cc_flags']=='0000'):return False
 return policy=='any' or (policy=='moon' and r['moon_masked']!='00') or (policy=='clear' and r['moon_masked']=='00')
def visits():
 R=sorted(read('rawneo'),key=lambda r:float(r['mjd']))
 published={int(q['vid']):q for q in read('neowise')}
 assert len(R)==283
 V=[[]]
 for r in R:
  assert r['sid']==ID
  if V[-1]and float(r['mjd'])-float(V[-1][-1]['mjd'])>30:V.append([])
  V[-1].append(r)
 assert len(V)==21 and set(published)==set(range(21))-{16}
 out=[]
 for i,v in enumerate(V):
  for p in ['clear','moon','any']:
   pts=[r for r in v if clean(r,p)]
   if not pts:continue
   mjd=np.median([float(r['mjd'])for r in pts])
   if i in published:assert abs(mjd-float(published[i]['mjd']))<15
   for b in [1,2]:
    f=np.array([float(q[f'w{b}mpro'])for q in pts])
    m=np.median(f);s=np.median(abs(f-m))*1.4826
    ref=-2.5*np.log10(float(published[i]['W%d'%b])/[309.540,171.787][b-1]) if i in published else np.nan
    out.append(dict(vid=i,b=b,group=p,n=len(pts),mjd=mjd,mag=m,mad=s,min=f.min(),max=f.max(),published=ref,delta=m-ref))
 write('clean',out)
 return out
def missing(rows):
 p=[r for r in read('rawneo')if 59587<float(r['mjd'])<59594 and clean(r,'any')]
 ix=np.array([clean(r,'clear')for r in p])
 assert len(p)==20 and ix.sum()==3
 out=[]
 import itertools
 for b in [1,2]:
  y=np.array([float(r[f'w{b}mpro'])for r in p]);actual=np.median(y[ix])-np.median(y[~ix])
  st=[]
  for h in itertools.combinations(range(len(y)),3):
   sel=np.zeros(len(y),bool);sel[list(h)]=1
   st.append(np.median(y[sel])-np.median(y[~sel]))
  out.append(dict(b=b,n=len(y),diff=actual,exact=len(st),asextreme=np.sum(np.abs(st)>=abs(actual)-1e-10)))
 write('missing',out)
if __name__=='__main__':
 assert any(r['passed']=='1' for r in read('gate'))
 missing(visits())
