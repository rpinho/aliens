"""Score the frozen experiment without tuning the models."""
import csv, math
from pathlib import Path
from collections import defaultdict
from statistics import NormalDist

def wilson(k,n):
    z=1.95996398454
    p=k/n
    d=1+z*z/n
    m=(p+z*z/(2*n))/d
    h=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/d
    return max(0,m-h), min(1,m+h)

def score(data):
    out = {}
    for model, rows in data.items():
        assert len(rows) == 34
        assert [sum(role == r for role, _ in rows) for r in ['control','injection','stress','contaminant']]==[8,3,13,10]
        control=max((wilson(k,30000)[1],case) for (role,case),k in rows.items() if role=='control')
        inj=min((wilson(k,30000)[0],case) for (role,case),k in rows.items() if role=='injection')
        cont=max((wilson(k,30000)[1],case) for (role,case),k in rows.items() if role=='contaminant')
        ok=control[0]<=0.001 and inj[0]>=0.90
        out[model]=(ok,inj[0],control,inj,cont,ok and cont[0]<=0.01)
    return out

assert 0.000127 < wilson(0,30000)[1] < 0.000129
assert 0.999871 < wilson(30000,30000)[0] < 0.999873
assert abs(NormalDist().cdf(-4)-0.00003167124)<1e-11
path=Path('results')
rows=defaultdict(lambda:defaultdict(int))
seen=set()
with (path/'by_seed.csv').open() as source:
    for entry in csv.DictReader(source):
        model,seed,role,name,hits,trials=entry.values()
        key=(model,seed,name)
        assert key not in seen and model in ('A','B') and seed in ('1103','2707','6199')
        seen.add(key)
        assert int(trials)==10000 and 0<=int(hits)<=10000
        rows[model][role,name]+=int(hits)
assert set(rows['A'])==set(rows['B']) and len(seen)==204
with (path/'pooled.csv').open('w',newline='') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['role','scenario']+[f'{m}_{c}' for m in rows for c in ('hits','trials','rate','lower95','upper95')])
    for role,name in rows['A']:
        row=[role,name]
        for m in rows:
            k=rows[m][role,name]
            row+=[k,30000]+[f'{v:.8f}' for v in (k/30000,*wilson(k,30000))]
        w.writerow(row)
res=score(rows)
winner=max(((v[1],m) for m,v in res.items() if v[0]), default=(0,'NONE'))[1]
with (path/'decision.txt').open('w') as stream:
    for m,(ok,_,control,inj,cont,origin) in res.items():
        print(f'{m} screen={ok} origin={origin}',file=stream)
        for label,(bound,case) in zip(('max control upper','min injection lower','max contaminant upper'),(control,inj,cont)):
            print(f'  {label} {bound:.8f} ({case})', file=stream)
    print('Selected screen',winner,file=stream)
print((path/'decision.txt').read_text(),end='')
