import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from fit import *
from scipy.ndimage import map_coordinates
def plot():
 fig=plt.figure(figsize=(13.5,7.6),facecolor='#0a1724')
 fig.text(.04,.923,'A northern excess in the DESI 8378 Å field',color='white',size=23,weight='bold')
 fig.text(.04,.867,'VISTA / VIKING     •     5 and 7 March 2016     •     North up, east left     •     6″ field per panel',color='#b5ccde',size=13)
 g=np.linspace(-3,3,97)
 coords=np.stack(np.meshgrid(-g,g),axis=-1)
 for i,b in enumerate(['Z','Y','J','H','Ks']):
  obs=retrieve(b);a,c,J=obs[0];im=centered(a,c)
  p=psf([centered(q,u)for j,(q,u,K)in obs.items()if j])
  mask=np.linalg.norm(xy@np.linalg.inv(J).T,axis=-1)<.7
  power=(im[mask]@p[mask])/(p[mask]@p[mask])
  noise=np.median(abs(a[(disk>12)&(disk<17)]))*1.4826
  peak=np.max(im[mask])/noise
  for j,img in enumerate([im,im-power*p]):
   ax=fig.add_axes([.05+.183*i,.491-.316*j,.17,.302])
   raw=map_coordinates(img,(coords@J.T+24)[:,:,::-1].transpose(2,0,1),order=1)
   if j==0:ax.imshow(np.arcsinh(raw/noise),origin='lower',cmap='magma',extent=[-3,3,-3,3],vmin=-1,vmax=np.arcsinh(1.05*peak))
   else:ax.imshow(raw/noise,origin='lower',cmap='RdBu_r',extent=[-3,3,-3,3],vmin=-4,vmax=4)
   ax.add_patch(plt.Circle((-target[0],target[1]),.48,color='#16d2ba' if not j else '#172b42',lw=1.3,fc='none',fill=False))
   ax.plot(0,0,marker='+',markersize=10,color='white'if not j else '#172b42')
   ax.set_axis_off()
   if not j:ax.set_title(b+' band',color='white',fontsize=14,pad=7)
   if i==0 and j==0:
    ax.plot([-2.65,-1.65],[-2.55,-2.55],lw=2,color='white');ax.text(-2.15,-2.35,'1″',ha='center',color='white',size=10)
 fig.text(.05,.117,'Top   Observed light, scaled by band.     Bottom   Light left after subtracting a stellar profile, shown from −4 to +4 local noise units.',color='#d9e4ef',size=11)
 fig.text(.05,.065,'Cross   Primary star      Circle   Predicted neighbor      •      J, H and Ks use transferred positions. The images cannot identify the line emitter.',color='#b5ccde',size=11)
 fig.savefig('field.png',dpi=145)
if __name__=='__main__':plot()
