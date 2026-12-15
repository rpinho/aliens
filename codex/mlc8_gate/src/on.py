from test import *
import hashlib
def read(ml,i):
    name=ml/'cache'/str(72331+2*i)
    if not name.with_suffix('.json').exists():return None
    v=np.load(name.with_suffix('.npy'),allow_pickle=False)
    m=json.loads(name.with_suffix('.json').read_text())
    h=m['header']
    assert m['id']==72331+2*i and hashlib.sha256(v.tobytes()).hexdigest()==m['sha']
    assert (h['source_name']=='HIP62207')==(i in TRAIN)
    assert abs((h['tstart']-57543)*86400-(8647+T[i]))<.001 and h['tsamp']==17.986224128
    return standardized(v)
def wide(ml):
    scans=[]
    for i in TRAIN:
        v=read(ml,i)
        if v is None:
            print('missing',27+i)
            continue
        data=scan(v)
        scans.append(data)
        p,b,r,t=data
        print('on',27+i,'peak, strongest competitor, center, rate, tied tracks',p[6],np.max(np.delete(p,6)),b[6],r[6],t[6])
    if len(scans)<3:return None
    p,b,r,t=[np.stack(c)for c in zip(*scans)]
    ok=bool(peak_gate(p) and gate(b[:,6],r[:,6]))
    print('wide training gate',ok)
    return ok,b[:,6]
if __name__=='__main__':wide(Path(sys.argv[1]))
