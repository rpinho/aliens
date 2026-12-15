"""Recreate compact pixel cutouts from the three original tiles in this directory."""
from astropy.io import fits
from astropy.wcs import WCS
import csv, numpy as np
inputs=list(csv.DictReader(open('wise_field.csv')))
data={}
for b in [1,3,4]:
 img, hdr=fits.getdata(f'w{b}.fits',header=True)
 wcs=WCS(hdr)
 radec=np.array([[float(r['ra']),float(r['dec'])] for r in inputs])
 xy=wcs.all_world2pix(radec,0)
 xy0=np.round(xy).astype(int)
 chunks=np.array([img[y-9:y+10,x-9:x+10] for x,y in xy0])
 def shift(e,n):
  return wcs.all_world2pix(radec+np.stack((e/np.cos(np.radians(radec[:,1])), np.full(len(radec),n)),1)/3600,0)-xy
 transform=np.linalg.inv(np.stack((shift(1,0),shift(0,1)),axis=2))
 data[f'pix{b}']=chunks
 data[f'xy{b}']=xy-xy0
 data[f'jac{b}']=transform
np.savez_compressed('pixels.npz',**data)
