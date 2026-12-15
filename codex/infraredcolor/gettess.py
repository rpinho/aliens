import csv,numpy as np,hashlib,sys
from pathlib import Path
from astropy.io import fits
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
c=list(csv.DictReader(open("candidates.csv")))
ids=[c[0]["tic"]]+[r['tic'] for r in c if float(r["distance"])>=2 and abs(float(r["mag"])-float(c[0]["mag"]))<=1][:5]
data={}
with open("tess_files.csv","w") as out:
 w=csv.writer(out,lineterminator='\n');w.writerow(['id','sector','sha256','n','crowd','camera','ccd'])
 for k in ids:
  for s in (4,31,42,43,44,70,71):
   path=root/f'{k}_{s}.fits'
   with fits.open(path) as ff:
    h=ff[0].header;g=ff[1].header
    assert int(h["TICID"])==int(k) and int(h["SECTOR"])==s and g['BJDREFI']==2457000
    q=ff[1].data
    a=np.array([q[x] for x in ['TIME','PDCSAP_FLUX','SAP_FLUX','QUALITY','MOM_CENTR1','MOM_CENTR2']],dtype=float).T
    data[f"t{k}_{s}"]=a
    w.writerow([k,s,hashlib.sha256(path.read_bytes()).hexdigest(),len(a),g['CROWDSAP'],h['CAMERA'],h['CCD']])
np.savez_compressed('tess.npz',**data)
