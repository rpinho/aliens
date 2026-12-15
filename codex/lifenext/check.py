from color import *
assert len(R)==324 and len(set(col('id',str)))==324
assert np.array_equal(np.unique(cam,return_counts=True)[1],[124,200])
assert g[0]['source_id']=='2081900940499099136' and len(g)==324
assert len(json.load(open('hist_dl.json')))==140 and len(np.load('ccd.npz').files)==140 and len(json.load(open('ranges.json')))==202
discard=Path('pack.txt').read_text().splitlines()
assert len(discard)==18 and all(i.startswith('skip bad WCS ')and i.endswith(' 4') for i in discard)
assert not any(col('wcs')) and np.all(valid[~base,0])
assert np.sum(~base)==40 and sum(day=='2019-09-03')==32 and np.sum(transit(t)>0)==24
assert max(col('separation')[~base])<.2 and max(col('bad')[~base])==0
delta=(col('BJD')-Time(col('date',str),scale='utc').jd)*86400-col('exposure')/2
assert 260<min(delta)<max(delta)<305
assert np.allclose(transit(np.array([0,.4375,.3475,-.5])),[1,0,.5,0])
assert np.isnan(estimate([4.])[0])
assert .011<estimate([0])[0]<.013
assert set(q['fields'][:3])=={'fluxaper6','flux','fluxaper5'}
r=list(csv.DictReader(open('block.csv')))
assert len(r)==36 and max(float(i['recovered'])for i in r)<.31
assert all(int(i['n'])==int(i['nights55'])*int(i['nights81']) for i in r)
assert all(int(i['coverage55'])==int(i['coverage81'])==2 for i in r)
for ap in range(3):
 val=[float(i['scale'])for i in r if i['method']==str(ap)+'linear'and i['source']=='shape'and i['local']=='0']
 assert np.allclose(val,[2.3564353,1.128918,3.3220297][ap])
j=list(csv.DictReader(open('joint.csv')))
for ap in ('7','10'):
 arr=[i for i in j if i['radius']==ap];assert len(arr)==24
 assert arr[0]['source']==g[0]['source_id'] and arr[0]['aligned']=='1'
 assert sum(int(i['aligned'])for i in arr[1:])=={'7':2,'10':1}[ap]
 assert sum(int(i['matched'])for i in arr[1:])==4
print('324 positions and 324 frames, 18 skipped WCS, 36 methods, 32 event-day exposures, 24 inside template.')

def positives(radius):
 return {i['source'] for i in j if i['radius']==radius and i['aligned']=='1'}
assert positives('7') & positives('10') == {g[0]['source_id']}
