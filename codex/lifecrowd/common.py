from pathlib import Path
import json,csv,sys,warnings,itertools,hashlib
import numpy as np
from scipy.spatial import cKDTree
from astropy.io import fits
from collections import defaultdict
warnings.filterwarnings("ignore",category=RuntimeWarning)
T=2458730.164
event='2019-09-03'
cs=['kb55','kb81'];bs=['gp','rp']
def write(fn,rows):
 with open(fn,'w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
  w.writeheader()
  for r in rows:w.writerow({k:(f'{v:.9g}' if isinstance(v,(float,np.floating)) else v)for k,v in r.items()})
def gaia():
 rows=list(csv.DictReader(open('gaia.csv')))
 rows.sort(key=lambda r:r['source_id']!='2081900940499099136')
 def a(k):return np.array([float(r[k]or 'nan') for r in rows])
 s=np.array([np.cos(np.deg2rad(44.45684)),1.])*3600
 x=np.array([a('ra'),a('dec')]).T+np.nan_to_num(np.array([a('pmra'),a('pmdec')]).T)*.00367/s
 gran=a('phot_g_mean_mag');col=a('bp_rp')
 d=cKDTree(x*s).query(x*s,k=2)[0][:,1]
 return np.array([r['source_id']for r in rows]),x,s,d,gran,col
ids,pos,scale,nearest,mag,color=gaia()
times={r['id']:float(r['BJD']) for r in csv.DictReader(open('original.csv'))}
seq=json.load(open('sequence.json'))
def timegrid():
 grid=[]
 for c,b in itertools.product(cs,bs):
  grid.append([[times[str(r['id'])]-T for r in seq if r['date']==event and r['camera']==c and r['band']==b and r['visit']==k] for k in range(2)])
 return np.array(grid)
