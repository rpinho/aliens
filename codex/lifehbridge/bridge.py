from core import *
def code(r):return int(r['b']),r['mode'],r['method'],int(r['slope'])
def historical(A,b):
 series=[]
 for q in read('neowise'):
  m=-2.5*np.log10(float(q[f'W{b}'])/[309.54,171.787][b-1])
  series.append(dict(survey='neo',b=b,mjd=float(q['mjd']),mag=m))
 for q in read('visits'):
  series.append(dict(survey='unwise',b=b,mjd=float(q['mjd']),mag=float(q[f'w{b}'])))
 series.append(dict(survey='allwise',b=b,mjd=0.,mag=A[ID][f'w{b}']))
 for q in read('clean'):
  if q['vid']=='16'and q['group']=='clear'and int(q['b'])==b:series.append(dict(survey='missing',b=b,mjd=float(q['mjd']),mag=float(q['mag'])))
 for q in series:q['flux']=Z[b-1]*10**(-.4*q['mag'])
 return series
def run():
 A=match();G={code(r):r for r in read('gate')};groups=collections.defaultdict(list)
 for r in bundle(A):groups[code(r)].append(r)
 N=bundle(A,True)
 assert len(N)==24
 U=set(q['source']for q in read('unwise'))
 H={b:historical(A,b)for b in [1,2]}
 write('past',H[1]+H[2])
 out=[];contrasts=[]
 for q in N:
  b,t,m,k=code(q)
  gate=G[code(q)]
  if gate['passed']!='1':continue
  r=groups[code(q)]
  arr=np.array([z['ratio']for z in r])
  col=np.array([A[z['source']]['color']for z in r]);bright=np.array([A[z['source']]['w2']for z in r])
  gps={'all':np.ones(len(r),bool),'color':abs(col-A[ID]['color'])<.5,'bright':abs(bright-A[ID]['w2'])<1,'overlap':np.array([x['source']in U for x in r])}
  assert np.isclose(np.median(arr),float(gate['median']))
  for g,sel in gps.items():
   if sel.sum()<5:continue
   scale=np.median(arr[sel]);flux=q['pred']/scale
   h=H[b];peak=max(h,key=lambda x:x['flux'])
   old=lambda mjd:next(z['flux']for z in h if z['survey']=='neo'and abs(mjd-z['mjd'])<2)
   out.append(dict(b=b,mode=t,method=m,slope=k,group=g,n=int(sel.sum()),scale=scale,raw=q['pred'],flux=flux,mag=-2.5*np.log10(flux/Z[b-1]),extrap=q['lost'],allwise=flux/q['old'],j2019=flux/old(58494),j2024=flux/old(60320),peak=flux/peak['flux'],pmjd=peak['mjd'],psurvey=peak['survey']))
   if g=='all'and k==0:
    for row in h:
     contrasts.append(dict(**row,mode=t,method=m,ratio=flux/row['flux'],down95=flux*.95/row['flux']))
 write('modern',out);write('comparisons',contrasts)
 epochs=[]
 for b in [1,2]:
  for mode in modes:
   for date in ['j2024','j2019','peak','allwise']:
    for check in ['all','other']:
     v=[r[date]for r in out if r['b']==b and r['mode']==mode and (r['group']=='all')==(check=='all')]
     epochs.append(dict(b=b,mode=mode,vs=date,scale=check,minimum=min(v),maximum=max(v),down95=min(v)*.95,pass95=int(min(v)*.95>1.15)))
 write('envelopes',epochs)
if __name__=='__main__':run()
