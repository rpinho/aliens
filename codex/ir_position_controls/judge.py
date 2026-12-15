import csv
from collections import defaultdict
from math import sqrt
from pathlib import Path
def wilson(k,n):
    if not n: return None,None,None
    p=k/n
    z=1.95996398454
    r=1+z*z/n
    m=(p+z*z/(2*n))/r
    h=z*sqrt((p*(1-p)+z*z/(4*n))/n)/r
    return p,max(0,m-h),min(1,m+h)
assert 0.000127<wilson(0,30000)[2]<0.000129
path=Path('results')
tot=defaultdict(lambda:defaultdict(int))
seen=set()
with (path/'by_seed.csv').open() as f:
    for d in csv.DictReader(f):
        seed,role,name=d.pop('seed'),d.pop('role'),d.pop('case')
        assert seed in ('1409','4783','8209') and (seed,name) not in seen
        seen.add((seed,name))
        for k,v in d.items():
            tot[role,name][k]+=int(v)
assert len(tot)==54 and len(seen)==162
def fmt(vals):return ['' if v is None else f'{v:.8f}' for v in vals]
with (path/'pooled.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    base=list(next(iter(tot.values())).keys())
    w.writerow(['role','case',*base,'matched_rate','red_rate','A_all','B_all','X_all']+[k+s for k in ('A','B','X') for s in ('_rate','_lo95','_hi95')])
    for (role,name),d in tot.items():
        n=d['trials']
        assert n==30000 and d['both']<=min(d['A'],d['B'])<=max(d['A'],d['B'])<=d['red']<=d['matched']<=n
        assert d['X']<=d['red']
        w.writerow([role,name,*d.values(),*fmt([d[k]/n for k in ('matched','red','A','B','X')]),
                    *fmt([v for k in ('A','B','X') for v in wilson(d[k],d['red'])])])
def metric(k,role,upper,only=None):
    return (max if upper else min)((wilson(d[k],d['red'])[2 if upper else 1],name)
        for (r,name),d in tot.items() if r==role and (only is None or name==only))
with (path/'decision.txt').open('w') as out:
    winners=[]
    for k in ('A','B'):
        null=metric(k,'null',True)
        power=metric(k,'injection',False)
        nuisance=metric(k,'nuisance',True)
        passed=null[0]<=.01 and power[0]>=.8
        if passed:winners.append((power[0],k))
        print(k,'screen',passed,'origin',passed and nuisance[0]<=.01,'worst null upper',null,'worst power lower',power,'worst nuisance upper',nuisance,file=out)
    print('Selected',max(winners,default=(0,'NONE'))[1],file=out)
    null=metric('X','injection',True)
    power=metric('X','null',False,'co_located')
    print('Stationary exclusion',null[0]<=.01 and power[0]>=.8,'worst upper',null,'power lower',power,file=out)
print((path/'decision.txt').read_text())
