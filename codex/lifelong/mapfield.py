from probe import *
import numpy as np
from pathlib import Path
from astropy.wcs import WCS
import concurrent.futures
def header(i,off):
 p=Path(f'../data/{i}-header-{off}')
 if not p.exists():p.write_bytes(pull(i,off,14400))
 b=p.read_bytes();assert b.startswith(b'XTENSION')
 return fits.Header.fromstring(b,sep='')
def locate(n):
 i,k=n
 off=11520+k*49959360 if i!=12 else 17280+k*50803200
 h=header(i,off)
 w=WCS(h)
 x,y=w.all_world2pix(78.4438324,-25.186575,0)
 print(i,k,h['EXTNAME'],h['CTYPE1'],round(float(x)),round(float(y)),len(h.tostring()),flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(locate,[(1,1),(0,1),(10,1),(14,1),(12,0),(12,4),(12,24),(12,60)]))
