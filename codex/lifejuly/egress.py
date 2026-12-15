from fit import *
def scores(obs,offset):
 x,y,e=np.array(obs).T
 m=shape(x[:,None]-offset,24);w=e**-2
 center=lambda v:v-v.T@w/sum(w)
 a=center(m);b=center(y)
 return b@(w[:,None]*a),np.sum(a*a*w[:,None],0)
def main():
 a=[q for q in data()if q[2]=='HBB'];visit=int(target)
 k=np.linspace(-.014,.014,29)
 controls=sorted(set(r[1]//1 for r in a))
 out=[]
 for test in ['all','first36']:
  vals=[]
  for n in controls:
   pairs=[]
   for band in ['Johnson B','Johnson V']:
    tx=min(r[0]for r in a if int(r[1])==visit and r[3]==band)
    obs=sorted((x,m,e)for x,jd,w,b,m,e in a if int(jd)==n and b==band)
    z=[(x-obs[0][0]+tx,m,e)for x,m,e in obs if test=='all'or (x-obs[0][0])*1440<=36]
    pairs.append(scores(z,k))
   vals.append(pairs)
  assert controls[-2]==visit
  for name,arr in zip(['B','V','joint'],[np.array(vals)[:,0],np.array(vals)[:,1],np.sum(vals,axis=1)]):
   numer,norm=arr[:,0],np.sqrt(arr[:,1])
   assert norm.min()>0
   z=numer/norm
   mx=z.max(1);rank=int(sum(mx>=mx[-2]))
   out.append(dict(method=test,band=name,n=len(mx),score=mx[-2],rank=rank,control_best=np.delete(mx,-2).max(),z_at_mid=z[-2,14],scale_at_mid=z[-2,14]/norm[-2,14],expected_z_mid=norm[-2,14],expected_z_max=norm[-2].max()))
 write('egress.csv',out)
if __name__=='__main__':main()
