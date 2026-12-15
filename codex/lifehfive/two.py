from projection import *
import projection
rows=read('optical.csv')
def individual(meth):
 _,x,w,f=next(z for z in cases(meth)if z[0]=='summer26')
 out=[]
 for q in rows:
  ep=float(q['mjd']);c=float(q['coeff']);val=float(q['mag']);projection.tm=ep
  assert np.min(abs(ep-x))>0
  for fac in [1.25,1.30]:
   T,R,_=bounds(w,f,fac)
   stats=[]
   for t,r in zip(T,R):
    poly=project(x,w,f,t,r,fac)
    if poly is None:continue
    lo,hi,err=range_mag(poly,t,r,c)
    stats.append((lo-err,hi+err,lo+err,hi-err))
   a,b,d,e=np.array(stats).T
   out.append(dict(meth=meth,j=q['j'],mjd=ep,gap_min=np.min(abs(ep-x))*1440,fac=fac,shapes=len(a),mag=val,mag_lo=a.min(),mag_hi=b.max(),ok10=np.sum((d<=val+.1)&(e>=val-.1)),ok25=np.sum((d<=val+.25)&(e>=val-.25))))
 return out
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(2)as p: a,b=p.map(individual,['aperture','epsf'])
 write('individual.csv',a+b)
