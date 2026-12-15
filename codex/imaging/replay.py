"""Regenerate offline numerical tables and check saved control counts."""
import audit,inject,transfer
from audit import table
audit.run();inject.run();transfer.run()
for t in ['8378.4','8012.0','7847.2']:
 q,=[a for a in table('centroids') if a['dr']=='10' and a['line']==t and a['scale']=='0.85' and a['data']=='image']
 print(t,'offset',round(float(q['distance']),5),'n_ge',q['n_ge'],'/',q['n_ctrl'])
 assert int(q['n_ge'])=={'8012.0':23,'8378.4':0,'7847.2':45}[t]
a,=[a for a in table('injections') if a['line']=='8378.4' and a['weight']=='0.85' and a['added']=='1']
assert float(a['p10'])<float(a['observed'])<float(a['p90'])
for t in ('8378.4','8012.0'):
 data=[a for a in table('nearby') if a['line']==t and a['is_case']=='0']
 n=float(data[0]['n_control'])
 for r in [1.264,2.745,3]:
  subset=[a for a in data if float(a['sep'])<=r]
  print(t,r,'arcsec',len({a['psf_obj'] for a in subset}),'extended,',len({a['psf_obj'] for a in subset if a['compatible']=='1'}),'compatible of',int(n))
