from prep import *
def test():
 t,d,p,w0,a,f=spectra()
 X=[q for q in read('inputs/summer.csv')if q['detector']=='3']
 t=np.r_[[float(q['t'])for q in zobs()],t,[float(q['mjd'])for q in X]]
 w,l,h,x,r,o=obs()
 e=np.linspace(0,.35,3501)
 grid=[483.34,555.,581.,627.]
 tables=[]
 for T in grid:
  S,D,k=terms(x,r,T);tables.append(D)
 stack=np.stack([S,*tables])
 V=np.zeros((len(stack),len(t),len(e)))
 for i in range(len(t)):
  sel=r[i]>0
  V[:,i,:]=stack[:,i,sel]@np.exp(-e[None,:]*k[i,sel,None])
 star=V[0]
 smax=(h[2:,None]/star[2:,1:]).min(0)
 # M profile assumed common across epochs. Every thermal amplitude and temperature can vary except for each compared pair.
 pairs=[(j,m) for j in range(2,len(t))for m in range(len(t)) if t[m]>60800 and w[j]<w[m] and x[j].max()<x[m].min() and abs(t[j]-t[m])<=40]
 j,m=np.array(pairs).T
 delta=abs(t[j]-t[m])
 rows=[]
 for ti,T in enumerate(grid,1):
  dust=V[ti]
  slices=[]
  for a,b in zip(np.array_split(j,20),np.array_split(m,20)):
   Q=dust[a,:-1]/dust[b,1:]
   B=Q*h[b,None]+smax*np.maximum(0,star[a,:-1]-Q*star[b,1:])
   slices.append(B/l[a,None])
  z=np.vstack(slices)
  for cut in [1/86400,.1,1,2,4,7,14,40]:
   for mode in ['IR']:
    sel=(delta<=cut)&(j>1)
    R=z[sel]
    k=R.min(0).argmax()
    n=np.where(sel)[0][R[:,k].argmin()]
    rows.append(dict(mode=mode,T=T,maxgap=cut,pairs=sel.sum(),bound=z[n,k],E=e[k],j=j[n],m=m[n],dt=delta[n]))
 save('within.csv',rows)
if __name__=='__main__':test()
