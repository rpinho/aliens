from franz import *
data={};logs={}
for x,r in [*jobs(),*extra()]:
 label=x['cand_id']+'_'+str(r['id'])
 a=np.load(Path('../cache')/(label+'.npz'));data[label]=a['raw'];logs[label]=json.loads(str(a['reads']))
np.savez_compressed('windows.npz',**data);Path('reads.json').write_text(json.dumps(logs,indent=1))
