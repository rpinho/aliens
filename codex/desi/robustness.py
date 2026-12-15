"""Optional: drop each strongest companion and flag bad cores in real and offset fits."""
from mask import *
def trial(xs,p,m):
 values=[]
 for k in groups[m]:
  w=p*REST[k]/REST[m]
  cand=[x for x in xs.values() if x.w[0]+20.01<w<x.w[-1]-20.01]
  x=min(cand,key=lambda x:abs(x.w.mean()-w))
  values.append(x.line(w)[2] if core(x,w)[1] else 0.)
 values=np.array(values)
 return np.sum(values)/np.sqrt(6), (np.sum(values)-np.max(values))/np.sqrt(5)
def run():
 ans=[];xcheck=[]
 for r in {r['hp']:r for r in rows}.values():
  h=r['hp'];xs={b:coadd(h,b) for b in 'BRZ'}
  for q in {r['hp']:r for r in rows if r['cam']=='z'}.values():
   hp=q['hp'];l=float(q['line']);peak=stats(coadd(hp,'Z'),l)['best'];m='Ha' if hp=='9048' else 'O3'
   xcheck.append(dict(source=float(r['line']),tested=l,primary=xs['Z'].line(peak)[2],secondary=trial(xs,peak,m)[0]))
   if hp!=h:continue
   z,trim=trial(xs,peak,m)
   ctrl=[]
   for n in range(-625,626):
    if abs(n)<=25:continue
    ctrl.append(np.max([trial(xs,peak+.8*n,name) for name in groups],axis=0))
   ctrl=np.array(ctrl)
   ans.append(dict(line=l,model=m,covered_stack=z,n_ge=sum(ctrl[:,0]>=z),trimmed=trim,n_ge_trim=sum(ctrl[:,1]>=trim),max_trim=max(ctrl[:,1]),N=len(ctrl)))
 writer('robust.csv',ans);writer('xcheck.csv',xcheck)
if __name__=='__main__':run()
