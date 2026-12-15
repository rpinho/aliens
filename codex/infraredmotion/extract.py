from pathlib import Path
import numpy as np,pyarrow.parquet as pq,astropy_healpix as hp,astropy.units as u
import csv,hashlib,json
def rows(p):return list(csv.DictReader(open(p)))
def dump(p,rr):
 with open(p,'w') as f:
  w=csv.DictWriter(f,fieldnames=rr[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rr)
def main():
 ref=Path('../nine.parquet')
 assert hashlib.md5(ref.read_bytes()).hexdigest()=='708a053e852b9b108c73269f42a15a2e'
 g=sorted([s for s in rows('../field.csv') if all(s[f] for f in ['pmra','pmdec','ruwe']) and float(s['ruwe'])<1.4 and int(hp.lonlat_to_healpix(float(s['ra'])*u.deg,float(s['dec'])*u.deg,32,order='nested'))==9],key=lambda s:s['source_id'])
 dump('gaia.csv',g)
 print('Gaia',len(g),'WISE',pq.ParquetFile(ref).metadata.num_rows)
 cols='ra dec flux dflux qf fracflux EPOCH FORWARD MJDMEAN primary band unwise_detid coadd_id flags_unwise flags_info'.split()
 ra,dec=[[float(s[q]) for s in g] for q in ['ra','dec']]
 # Sorted search on a larger, static window around each reference to expose residual ambiguities.
 found=[]
 for a in pq.ParquetFile(ref).iter_batches(batch_size=131072,columns=cols):
  x,y=[a.column(q).to_numpy() for q in ['ra','dec']]
  ids=np.argsort(x);xy=x[ids]
  for s,xx,yy in zip(g,ra,dec):
   lo,hi=np.searchsorted(xy,xx+np.array([-5.,5.])/3600)
   kk=ids[lo:hi];dd=np.hypot((x[kk]-xx)*np.cos(np.deg2rad(yy)),y[kk]-yy)*3600
   for j in kk[dd<4.]:
    found.append(dict(source=s['source_id'],**{q:a.column(q)[j].as_py() for q in cols}))
 found.sort(key=lambda r:(r['source'],r['band'],r['MJDMEAN'],r['unwise_detid']))
 dump('unwise.csv',found);print('raw cutouts',len(found))
if __name__=='__main__':main()
