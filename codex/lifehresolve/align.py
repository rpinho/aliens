import numpy as np
from scipy.spatial import cKDTree
from raw import *
from model import data,im,band,fi,ga,frame
def offset(path):
 files=[];stats=[];pixels=[];headers=[]
 for j,r in enumerate(frame):
  if r['band'].startswith('K'):continue
  full,h=fits.getdata(raw/r['file'],header=True)
  if 'SKYMAG'in h:del h['SKYMAG']
  w=WCS(h).celestial
  ii=np.where((fi==j)&(data[:,-1]>20))[0]
  old=data[ii,2:4]+data[ii,4:6]
  peaks=[];valid=[]
  for i in np.flatnonzero(ids[ga[ii]]!=ID):
   u,v=data[ii[i],2:4].astype(int)
   p=full[v-16:v+17,u-16:u+17].astype(float)
   if np.isfinite(p).mean()<.7:continue
   m=np.nanmedian(p);sn=np.nanmedian(abs(p-m))*1.483
   if sn<=0 or (np.nanmax(p)-m)/sn<15:continue
   y,x=np.unravel_index(np.nanargmax(p),p.shape);d=np.array([x,y])-16+np.array([u,v])-old[i]
   if np.linalg.norm(d)>16:continue
   valid.append(i);peaks.append(d)
  q=cKDTree(old[valid]);dist,idx=q.query(old,k=17)
  ok=(dist[:,0]<.01)
  train=idx[:,:16].copy();train[ok]=idx[ok,1:]
  assert np.all(np.array(valid)[train]!=np.arange(len(ii))[:,None])
  d=np.median(np.array(peaks)[train],axis=1)
  loc=old+d
  for i,k in enumerate(ii):
   x,y=np.rint(loc[i]).astype(int)
   stamp=full[y-5:y+6,x-5:x+6]
   files.append([len(stats),ga[k],x,y,loc[i,0]-x,loc[i,1]-y,*data[k,6:]])
   pixels.append(stamp)
  stats.append(dict(r,train=len(valid),n=len(ii),dx=np.median(d[:,0]),dy=np.median(d[:,1])))
  headers.append(w.to_header(relax=True).tostring())
 save('localframes',stats)
 np.savez_compressed(path,data=files,im=np.array(pixels,dtype='f4'),headers=np.array(headers,dtype='S'))
if __name__=='__main__':offset('local.npz')
