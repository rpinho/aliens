"""Offline rerun and numerical checks. Execute with python3 -B replay.py."""
import subprocess,sys
for name in ['color','light','overlap','overlap --primary','physical']:
 subprocess.run([sys.executable,'-B',name.split()[0]+'.py',*name.split()[1:]],check=True)
from color import *
cc=read('controlcolor');sec=read("sectors");corr=read("correlation")
assert len(cc)==129 and sum(float(r['color_range'])>=.235 for r in cc)==0
assert all(float(r['color_range'])<.155 for r in cc[1:]) and abs(float(cc[0]['color_range'])-.2349516)<1e-6
assert abs(float(cc[0]["dF1_dF2"])-.6923167)<1e-6
assert len(sec)==84
pdc=[r for r in sec if r['mode']=='PDC']
periods=[];largest=0
for j in range(7):
 q=pdc[j*6:j*6+6]
 assert q[0]['id']=='387517877'
 periods.append(float(q[0]['period']))
 largest+=int(float(q[0]['range90_pct'])>max(float(r['range90_pct']) for r in q[1:]))
assert largest==5 and max(sum(abs(np.array(periods)/p-1)<=.05) for p in periods)<3
rband=[r for r in corr if r['mode']=='PDC' and r['filter']=='r' and r['omit']=='None']
assert len(rband)==6 and int(rband[0]['n'])==56 and float(rband[0]['rho'])>.61 and max(float(r['rho']) for r in rband[1:])<.18
print('Verified color, TESS and ZTF checks.')
