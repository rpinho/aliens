from late import *
ml=Path('..')
diagnostic(ml)
assert wide(ml)[0]
c=np.load(ml/'deliver/snippet.npz',allow_pickle=False)
j0=70989568-(70992297-8192)
for i in range(6,12):
    j=27+i;src=ml/'cache'/str(72331+2*i)
    meta=json.loads(src.with_suffix('.json').read_text())
    a=np.load(src.with_suffix('.npy'),allow_pickle=False)
    assert abs((meta['header']['tstart']-57543)*86400-c['t'][i-6])<.001
    assert (a[:,j0:j0+4096].tobytes()==c['y'][i-6].tobytes())
    for d in (-2,-1,1,2):
        assert (a[:,j0+d:j0+d+4096].tobytes()!=c['y'][i-6].tobytes())
    print(j,'compact pixels verified',a.shape[0]*4096)
t=np.arange(-15,16,2)*17.986224128/2
assert np.array_equal(np.rint(t*.14/DF),np.rint(t*.15/DF))
for j in (8,10):
    a=read(ml,j)
    power,b,r,ties=scan(a)
    assert r[6]==.14 and ties[6]==2
    print('rate tie',j+27,'0.14, 0.15')
