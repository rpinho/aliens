import json,hashlib,csv,numpy as np
from pathlib import Path
rows=[];windows=[];ranges=[]
for i in range(12):
 p=np.load('../raw/window%d.npz'%i)
 x=p['x'];a=json.loads(str(p['meta']));index=json.loads(str(p['ranges']))
 assert a['scan']==i and a['bytes']==sum(q[1] for q in index)
 rows.append(a);windows.append(x)
 for offset,n,h in index:ranges.append([i,offset,n,h])
with open('ranges.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['scan','offset','bytes','sha256']);w.writerows(ranges)
Path('headers.json').write_text(json.dumps(rows,indent=2)+'\n')
np.savez_compressed('powers.npz',power=np.stack(windows))
print(len(ranges),sum(x['bytes'] for x in rows))
