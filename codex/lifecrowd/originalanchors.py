from legacy import *
def evaluate():
 roster,zeros=oldrefs();bycam=[];rows=[]
 for c in cs:
  bydate={}
  for d in sorted(set(dt[cam==c])):
   values=[]
   for b in bs:
    j=list(itertools.product(cs,bs)).index((c,b));k=(dt==d)&(cam==c)&(band==b)
    estimates=[]
    for ap in range(2):
     rs=roster[j,ap]
     ref=obs[k,:,ap][:,rs]-np.array([zeros[j,ap][s] for s in rs])
     y=obs[k,0,ap]-np.nanmedian(ref,axis=1)
     y[np.isfinite(ref).sum(1)<9]=np.nan
     h=y.reshape(2,4)
     if (np.isfinite(h).sum(1)<3).any():estimates.append(np.nan)
     else:estimates.append(np.diff(np.nanmedian(h,axis=1))[0])
    values.append(estimates)
   if np.isfinite(values).all():bydate[d]=np.array(values)
  bycam.append(bydate)
 target=np.vstack([z.pop(event)for z in bycam])
 expected=np.array([float(r[k])for r in csv.DictReader(open('offsets.csv'))if (r['tic'],r['source'],r['shift'])==('185336364','PDC','0')for k in ('d55g','d55r','d81g','d81r')])[:,None]
 check=next(csv.DictReader(open('rerank.csv')))
 assert np.allclose([[float(check[f'k{i}_{j}'])for j in range(2)]for i in range(4)],target,atol=1.e-9)
 cases=list(itertools.product(*[z.keys()for z in bycam]))
 store=np.stack([np.vstack([z[d]for z,d in zip(bycam,c)])for c in cases])
 hit=lambda y:np.all(y*expected>0,axis=(-2,-1))
 score=lambda y:np.sum(y*expected,axis=(-2,-1))/(2*np.sum(expected**2))
 rms=lambda y:np.mean((y-expected)**2,axis=(-2,-1))**.5
 print('available',*[len(a)for a in bycam],'target',round(score(target),5),'hits',sum(hit(store)),'closer',sum(rms(store)<=rms(target)),'at least',sum(score(store)>=score(target)),'of',len(store),'sign recovery',round(np.mean(hit(store+expected)),4))
 for dates,y in zip(cases+[(event,event)],list(store)+[target]):
  rows.append(dict(d55=dates[0],d81=dates[1],sign=int(hit(y)),scale=score(y),rms=rms(y),control=int(hit(y+expected)),**{f'k{i}_{j}':y[i,j]for i in range(4)for j in range(2)}))
 write('oldanchors.csv',rows)
if __name__=='__main__':evaluate()
