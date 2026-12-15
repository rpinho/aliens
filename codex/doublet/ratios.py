from compare import *
def fit_ratio(src,ratio):
 def cost(p):
  x,v=p
  res=[]
  for a in src:
   shape=a.line(x,v)+ratio*a.line(x*R,v)
   scale=max(0,shape@a.y/(shape@shape))
   res.extend(a.y-scale*shape)
  return res
 lo=(C/R-2,.1);hi=(C+2,130)
 opt=[]
 for x in [C/R,(C/R+C)/2,C]:
  for v in [5,48,100]:
   y=least_squares(cost,[x,v],bounds=(lo,hi),max_nfev=350,x_scale=[1,30],ftol=1.e-7)
   if not y.success:continue
   opt.append((2*y.cost,*y.x))
 return min(opt)
def go():
 rows=[];px=[Pixels(k,18,1,False) for k in keys]
 sing=fit(px,'single')[0]
 for ratio in [0,.2,.35,.4,.5,.7,1,1.2,1.5]:
  score,x,v=fit_ratio(px,ratio)
  rows.append(dict(ratio=ratio,chi2=score,delta=score-sing,x=x,v=v))
  print(ratio,round(score,3),round(score-sing,3),round(x,3),round(v,2))
 with open('ratios.csv','w') as file:
  w=csv.DictWriter(file,list(rows[0]));w.writeheader();w.writerows(rows)
 for z in [0.,.35,1.,1.5]:
  for a,flux in zip(px,[3.,4.,5.]):a.y=flux*(a.line(7847.44,28.)+z*a.line(7847.44*R,28.))
  p=measure(px)
  if z==0:
   assert p['single_chi']<1e-7 and p['delta']>0
  else:assert abs(p['ratio']-z)<.001 and p['delta']<0 and abs(p['doublet_blue']-7847.44)<.001
 print('Noiseless single and three doublet injections passed.')
if __name__=='__main__':go()
