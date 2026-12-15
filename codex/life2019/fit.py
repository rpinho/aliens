from fitlib import *
def collect():
 rows=read('merged.csv')
 print('all rows',len(rows),'unique',len({tuple(r.values())[1:]for r in rows}))
 out=[];known=set()
 for r,t in zip(rows,bjd([float(a['jd'])for a in rows])):
  key=tuple(r.values())[1:]
  if key in known:continue
  known.add(key)
  try:e=float(r['err']);m=float(r['mag'])
  except ValueError:continue
  if not (np.isfinite(e+m) and e>0 and r['band']in ['Cousins R','Cousins I','Johnson V','Johnson B']):continue
  out.append((r['observer']+'_'+r['band'][-1],r['date'][:10],t,m,e))
 a=[]
 for g in sorted(set(r[0]for r in out)):
  group=[r for r in out if r[0]==g]
  off=[r for r in group if abs(r[2]-T)>1.4375]
  test=[r for r in group if abs(r[2]-T)<.4375]
  if not test:continue
  train=sorted(set(r[1]for r in off));q=np.array([np.median([r[3] for r in off if r[1]==n]) for n in train])
  print('group',g,'in',len(test),'control dates',len(train))
  if len(train)<3:continue
  ref=np.median(q);scatter=max(.003,1.4826*np.median(abs(q-ref)))
  for _,n,t,m,e in test:
   a.append([g,n,t,m-ref,max(e,scatter),1.2533*max(scatter,np.median([r[4]for r in off]))/np.sqrt(len(train))])
 with open('event.csv','w')as f:csv.writer(f).writerows([['group','night','t','delta','sigma','base_err']]+a)
 return a
def fit(a,amp=.004,box=False):
 n=len(a)
 if not n:return
 t,y,s,e=np.array([r[2:]for r in a]).T
 M=np.full(n,.01)if box else .011*np.clip((.4375-abs(t-T))/.18,0,1)
 m=-2.5*np.log10(1-M)
 group=np.array([r[0]for r in a])
 obs=np.array([g.split('_')[0]for g in group])
 night=np.array([o+r[1]for o,r in zip(obs,a)])
 C=np.diag(s**2)+(night[:,None]==night[None,:])*amp**2+(group[:,None]==group[None,:])*e[:,None]*e[None,:]
 w=np.linalg.solve(C,m);s0=np.sqrt(m@w)
 score=y@w/s0
 rng=np.random.default_rng(370444)
 raw=rng.normal(size=(8192,n))@np.linalg.cholesky(C).T
 noise=raw@w/s0
 print('n',n,'nights',len(set(night)),*sorted(set(obs)),'scale, score, expected, recovered and FP',*[round(i,4)for i in [score/s0,score,s0,np.mean((raw+m)@w/s0>2.32635),np.mean(noise>2.32635)]])
 blocks=np.array([y[night==g]@w[night==g]/s0 for g in sorted(set(night))]);assert np.isclose(sum(blocks),score)
 print('swap >= observed',sum(rng.choice([-1,1],(8192,len(blocks)))@blocks>=score-1e-7))
a=collect()
fit(a);fit(a,.008);fit(a,.004,True)
for who in sorted(set(r[0].split('_')[0]for r in a)):
 print('omit',who);fit([r for r in a if not r[0].startswith(who+'_')])
