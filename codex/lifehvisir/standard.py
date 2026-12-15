from download import *
s=[r for r in csv.DictReader(open('night.csv'))if r['dp_cat']=='CALIB'and r['dp_type']=='STD'and r['filter_path']=='B10.7'and r['dp_tech']=='IMAGE,CHOPNOD']
assert len(s)==6
with cf.ThreadPoolExecutor(2)as pool:rows=list(pool.map(worker,s))
with open('standard.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['file','compressed_bytes','compressed_sha256','fits_bytes','fits_sha256']);w.writerows(rows)
