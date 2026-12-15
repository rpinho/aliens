from raw import *
from astropy.time import Time
from astropy.coordinates import SkyCoord,get_body_barycentric
from astropy import units as u
from astropy.utils import iers
iers.conf.auto_download=False
def run():
 mjd=np.arange(Time('2026-12-13').mjd,Time('2031-01-01').mjd)
 t=Time(mjd,format='mjd')
 epoch=(mjd-57388.5)/365.25
 a,d=np.deg2rad(sky[-1]);A=np.array([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)])
 E=np.array([-np.sin(a),np.cos(a),0.]);N=np.cross(A,E)
 earth=get_body_barycentric('earth',t).xyz.value.T;sun=get_body_barycentric('sun',t).xyz.value.T
 solar=sun-earth;solar/=np.linalg.norm(solar,axis=1)[:,None]
 angle=np.rad2deg(np.arccos(solar@A))
 pos=sky[-1]+motion[-1]*epoch[:,None]/conv[-1]
 sp=SkyCoord(pos[:,0]*u.deg,pos[:,1]*u.deg)
 ref=sky[-1]+axis*.469600/conv[-1]
 fixed=SkyCoord(*ref,unit='deg')
 independent=sp.separation(fixed).arcsec
 nominal=speed*epoch-.469600
 assert np.max(abs(independent-nominal))<.0001
 off=motion[-1]*epoch[:,None]-.004314876*earth@np.stack([E,N],axis=1)
 sep=np.linalg.norm(off-axis*.469600,axis=1)
 apparent=sky[-1]+off/conv[-1]
 # approximate apparent solar coordinates in equator of date. Compare window edges only.
 jd=t.jd-2451545.;L=np.deg2rad(280.46+.9856474*jd);g=np.deg2rad(357.528+.9856003*jd)
 lam=L+np.deg2rad(1.915*np.sin(g)+.020*np.sin(2*g));eps=np.deg2rad(23.439-.0000004*jd)
 other=np.rad2deg(np.arccos(np.column_stack([np.cos(lam),np.cos(eps)*np.sin(lam),np.sin(eps)*np.sin(lam)])@A))
 assert np.max(abs(other-angle))<.6
 rows=[]
 for lo,hi in [(85,135),(90,130)]:
  index=np.where((angle>=lo)&(angle<=hi))[0]
  for z in np.split(index,np.where(np.diff(index)!=1)[0]+1):
   i=z[len(z)//2]
   rows.append(dict(lo=lo,start=t[z[0]].isot[:10],end=t[z[-1]].isot[:10],mid=t[i].isot[:10],nominal=nominal[i],separation=sep[i],widths=sep[i]/.157,min_sep=sep[z].min(),min200=max(0,sep[z].min()-.2),min500=max(0,sep[z].min()-.5),two=int(sep[z].min()-.5>=.314),three=int(sep[z].min()-.5>=.471),ra=apparent[i,0],dec=apparent[i,1],r0=ref[0],d0=ref[1],max_sun_error=np.max(abs(angle[z]-other[z]))))
 save('windows',rows)
 obs=[]
 for F in [11.75,12.88,14.,15.,17.,18.98,20.]:
  for base in [11.75,12.88]:
   low=max(0,F-base);peak=.7*low
   obs.append(dict(total=F,star_cap=base,required_w2=low,min460=peak,nom460=low,max460=1.3*low,noise5=peak/5,noise95=peak/6.645))
 save('flux',obs)
if __name__=='__main__':run()
