import sys
from pathlib import Path
sys.path.insert(0,str(Path('../../radio_recovery/deliver').resolve()))
from power import *
test()
x=dict(cand_id='G21a',f_pub_mhz=4199.501373)
rs=[read(Path(f'../../radio_recovery/deliver/records/{j}.json'))for j in range(537569,537585,3)]
with ThreadPoolExecutor(4)as pool:list(pool.map(task,[(x,r)for r in rs]))
d={};logs={}
for r in rs:
 k='G21a_'+str(r['id'])
 a=np.load('../cache/'+k+'.npz');d[k]=a['raw'];logs[k]=json.loads(str(a['reads']))
np.savez_compressed('window.npz',**d);Path('reads.json').write_text(json.dumps(logs,indent=1))
