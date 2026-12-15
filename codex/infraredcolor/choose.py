from tessfetch import *
from astropy.io import fits
import collections,math
n=collections.defaultdict(list)
for r in csv.DictReader(open("neigh")):
 n[r["target_name"]].append(r)
ids=[k for k,v in n.items() if len(set(r['obs_id'] for r in v))==7]
list(cf.ThreadPoolExecutor(3).map(get,[(k,4) for k in ids]))
table=[]
for k in ids:
 h=fits.getheader(f"{k}_4.fits")
 dist=60*math.hypot((float(h["RA_OBJ"])-43.54827)*math.cos(math.radians(5.88271)),float(h["DEC_OBJ"])-5.88271)
 table.append(dict(tic=k,distance=dist,mag=float(h["TESSMAG"])))
table.sort(key=lambda r:r['distance'])
with open('candidates.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=table[0].keys(),lineterminator='\n');w.writeheader();w.writerows(table)
chosen=[r["tic"] for r in table if r["distance"]>=2 and abs(r["mag"]-table[0]["mag"])<=1][:5]
print(table,chosen,flush=True)
list(cf.ThreadPoolExecutor(3).map(get,[(k,s) for k in chosen for s in sectors[1:]]))
