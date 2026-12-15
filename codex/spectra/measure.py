"""Independent directional flux test in ESO KiDS imaging."""
import csv
import numpy as np
def save(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def align(b,cw=.30):
 p=np.load('kids_stamps.npz')
 im=p[b].astype(float); pos=p[b+'xy']
 iy,ix=np.indices(im.shape[1:])-20
 e=-(ix-pos[:,0,None,None])*.2;n=(iy-pos[:,1,None,None])*.2
 sky=np.nanmedian(np.where(np.hypot(e,n)>3.3,im,np.nan),axis=(1,2),keepdims=True)
 y=im-sky
 a=d=0.
 for _ in range(18):
  w=np.exp(-((e-a)**2+(n-d)**2)/(2*cw*cw))*y
  norm=w.sum(axis=(1,2),keepdims=True)
  a=np.clip((w*e).sum(axis=(1,2),keepdims=True)/norm,-.6,.6)
  d=np.clip((w*n).sum(axis=(1,2),keepdims=True)/norm,-.6,.6)
 return e-a,n-d,y,a.ravel(),d.ravel()
def sweep(b,cw=.30,aw=.38):
 e,n,y,e0,n0=align(b,cw)
 def aperture(x,d):
  return (np.exp(-((e-x)**2+(n-d)**2)/(2*aw*aw))*y).sum(axis=(1,2))
 v0=aperture(0.,0.)
 phi0=np.arctan2(.184,1.250);rho=np.hypot(.184,1.250)
 angles=phi0+np.arange(36)*np.pi/18
 vals=np.stack([aperture(rho*np.sin(a),rho*np.cos(a)) for a in angles])
 excess=(vals-np.roll(vals,18,axis=0))/v0
 return excess,e0,n0,v0
def run():
 results=[];raw=[]
 for b in ['r','g','i1','i2','u']:
  for cw,aw in [(.30,.38),(.25,.38),(.45,.38),(.30,.28),(.30,.50)]:
   excess,e0,n0,v0=sweep(b,cw,aw)
   actual=excess[0,0];controls=excess[:,1:];ai=np.argmax(excess[:,0])
   results.append(dict(band=b,core=cw,width=aw,excess=actual,max_actual=excess[ai,0],rotation_deg=(10*ai+180)%360-180,median=np.median(controls[0]),mad=np.median(abs(controls[0]-np.median(controls[0]))),n_ctrl=controls.shape[1],n_ge=sum(controls[0]>=actual),n_max_ge=sum(np.max(controls,axis=0)>=actual),max_ctrl=np.max(controls),n_nonpositive=sum(v0<=0)))
   if (cw,aw)==(.3,.38):
    for i in range(len(e0)):raw.append(dict(band=b,row=i,e0=e0[i],n0=n0[i],core=v0[i],fixed=excess[0,i],max_excess=np.max(excess[:,i])))
 save('directions',results);save('checks',raw)
if __name__=='__main__':run()
