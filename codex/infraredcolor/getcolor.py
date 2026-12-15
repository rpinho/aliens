from pathlib import Path
import sys,csv
parent=Path(sys.argv[1] if len(sys.argv)>1 else '../infraredmotion')
def read(s):return list(csv.DictReader(open(parent/f'{s}.csv')))
ids=set(r['source'] for r in read("controls"))|{"5628404318169472"}
with open('unwise.csv','w') as f:
 w=csv.DictWriter(f,fieldnames="source band MJDMEAN FORWARD flux dflux qf fracflux coadd_id".split(),extrasaction='ignore',lineterminator='\n')
 w.writeheader()
 for r in read('unwise'):
  if r['source'] in ids and r['primary']=='1' and float(r['qf'])>.9 and float(r['fracflux'])>.9 and float(r['flux'])>20*float(r["dflux"])>0:w.writerow(r)
