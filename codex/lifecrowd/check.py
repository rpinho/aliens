from pairs import *
def read(s):return list(csv.DictReader(open(s+'.csv')))
assert len(seq)==len(set(r['id'] for r in seq))==288 and np.sum(data['wcs']>0)==20
assert np.isnan(obs[data['wcs']>0]).all() and not np.any(data['wcs']<0)
a=np.load('series.npz')
assert len(a['tic'])==26 and a['tic'][0]==185336364
assert len(set(a['tic']))==26 and 1.94<nearest[0]<1.96<sep[0]
assert np.sum(np.isfinite(obs[dt==event,0,:2]))==64
assert np.allclose(timegrid().mean(2)[:,0],[-.44939,-.45499,.21168,.20580],atol=1e-5)
for row in read('offsets'):
 if row['tic']=='185336364':assert row['aligned']=='1'
a=read('rerank')
# Group by star ID before comparing the two apertures.
def signs(r):return all((float(r[f'k{k}_{j}'])>0 if k<2 else float(r[f'k{k}_{j}'])<0)for k in range(4)for j in range(2))
assert all(int(r['hit'])==signs(r) for r in a)
assert len(a)==342 and len(set(r['id']for r in a))==342
assert len([r for r in a if r['hit']=='1'])==10
assert a[0]['id']==ids[0] and a[0]['hit']=='1'
ref=next(r for r in a if r['id']=='2081873555787623936')
assert ref['hit']=='1' and ref['complete']=='1' and abs(float(ref['G'])-g[0])<.1
assert not set(i['source']for i in read('oldjoint') if i['source']!=ids[0])&set(i['id']for i in a if i['hit']=='1')
assert all(r['target_hit']=='0'for r in read('selection'))
assert all(int(r['nvalid_center'])==int(r['nrefs'])for r in read('factor'))
curve=read('oldanchors')
assert len(curve)==33 and curve[-1]['sign']=='1' and curve[-1]['d55']==event
assert sum(int(r['sign'])for r in curve[:-1])==4
assert sum(int(r['control'])for r in curve[:-1])==6
assert len(read('night'))==144
assert all(float(r['scale_reject'])<.9 for r in read('trials') if r['form']=='injected')
assert all(float(r['power'])<.5 for r in read('astrometry'))
print('288 unique LCO frames, 26 TESS series, 9 comparison sign matches plus target, 4/32 off-night matches, no reliable detection.')
