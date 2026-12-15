from pathlib import Path
import json,re
raw=json.load(open('../../mlc3_control/src/prior.json'))['cadences'][0]
early=[]
for rec in raw['T4']:
 m=re.search(r'_57543_(\d+)_HIP\d+_(\d{4})\.gpuspec',rec['scan'])
 assert m
 if int(m[2]) in range(27,33):
  early.append((int(m[2]),int(m[1]),rec['f_found']))
early.sort()
assert [r[0]for r in early]==list(range(27,33))
target=[(i,t,r['track_f_wide'])for i,t,r in zip([33,35,37],[8647,9397,10165],raw['T1a']['per_on'],strict=True)]
l=json.loads('['+Path('../../mlc3_control/src/ratio.py').read_text().split('y=-np.array([')[1].split(']')[0]+']')
assert len(l)==9
json.dump([dict(scan=i,time_s=t,f3_mhz=f,neg8=v)for (i,t,f),v in zip(early+target,l)],open('input.json','w'),indent=1)
