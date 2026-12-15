from collections import defaultdict
from pathlib import Path
import csv
from judge import wilson,fmt
path=Path('results')
d=defaultdict(lambda:defaultdict(int))
seen=set()
with (path/'referee_by_seed.csv').open() as f:
    for row in csv.DictReader(f):
        seed,role,name=row.pop('seed'),row.pop('role'),row.pop('case')
        assert seed in ('9631','12421','16229') and (seed,name) not in seen
        seen.add((seed,name))
        for k,v in row.items():d[role,name][k]+=int(v)
assert len(seen)==222 and len(d)==74
with (path/'referee.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['role','case','trials','matched','red','C','Y','both','C_all','Y_all','C_rate','C_lo95','C_hi95','Y_rate','Y_lo95','Y_hi95'])
    for (role,name),r in d.items():
        assert r['trials']==30000 and r['both']<=min(r['C'],r['Y'])<=max(r['C'],r['Y'])<=r['red']<=r['matched']<=30000
        w.writerow([role,name,*r.values(),*fmt([r['C']/30000,r['Y']/30000,*wilson(r['C'],r['red']),*wilson(r['Y'],r['red'])])])
def limit(k,role,upper,only=None):
    return (max if upper else min)((wilson(r[k],r['red'])[2 if upper else 1],name)
        for (group,name),r in d.items() if group==role and (only is None or name==only))
with (path/'referee_decision.txt').open('w') as o:
    null=limit('C','null',True)
    power=limit('C','injection',False)
    nui=limit('C','nuisance',True)
    ok=null[0]<=.01 and power[0]>=.8
    print('C screen',ok,'origin',ok and nui[0]<=.01,'null upper',null,'power lower',power,'nuisance upper',nui,file=o)
    null=limit('Y','injection',True)
    power=limit('Y','null',False,'co_located')
    print('Y stationary exclusion',null[0]<=.01 and power[0]>=.8,'null upper',null,'power lower',power,file=o)
    for s in [5,10,15,20,30,40,50,75,100,200]:
        prefix='s'+str(s)+'_'
        cases=[(int(name.split('_r')[-1]),r) for (_,name),r in d.items() if name.startswith(prefix+'r')]
        if s==50:cases=[(int(name[1:]),r) for (role,name),r in d.items() if role in ('injection','radius')]
        floor=min([radius for radius,r in cases if wilson(r['C'],r['red'])[1]>=.8],default=None)
        print(s,'mas per visit, first sampled midpoint radius (mas) meeting C power',floor,'tested',sorted(radius for radius,_ in cases),file=o)
print((path/'referee_decision.txt').read_text())
# Permanent regression checks for failure cases. These do not change grading.
def rate(table,case,method):
    row=next(v for (role,name),v in table.items() if name==case)
    return row[method]/row['red']
from judge import tot
assert rate(tot,'shuffled_moment','A')>.35 and rate(tot,'shuffled_moment','B')>.02
assert rate(d,'shuffled_moment','C')<.005 and rate(d,'random_pair','C')<.005
assert rate(d,'flux_shift','C')>.75 and rate(d,'reverse_shift','C')<.01
assert rate(d,'duplicate','C')>.01
assert rate(d,'r0','C')<.02 and rate(d,'s10_r0','C')>.90
assert rate(d,'co_located','Y')<.10 and rate(d,'s10_co','Y')>.90
assert d['stress','tight_match']['C']<1000 and d['radius','r1500']['C']>28000
assert d['attack','bias_only']['red']==0 and d['photometry','alternating']['red']==0
