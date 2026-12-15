from empirical import *
from epoch import *
from rv import binning
def table(p):return list(csv.DictReader(open(p+'.csv')))
assert sorted(set(part[k]))==list(range(18))
assert sorted(set(part[~k]))==[114,115,141,154,155,175,181,182]
assert np.all(np.diff(t)>0) and len(t)==192459
assert np.count_nonzero(physical&k)==65916
assert sum(quality[k]==0)>=sum(strict&k)==56346
assert np.allclose(shape(np.array([0,.3,.5]),np.array([.01,.01,.01])),[1,.1375/.18,0])
assert iso(2461421.46).startswith("2027-01-15T23:04")
assert iso(2454954.).startswith('2009-') and iso(2456500.).startswith('2013-') and iso(2457500.).startswith('2016-')
assert iso(2461419.8).startswith('2027-01-14T07:14')
assert abs(float(table('epoch')[3]['center_minutes'])-46.08)<1e-6
actual=table('flags')
assert actual[10]['strict']=='35' and actual[13]['manual']==actual[13]['SAP']=='20'
assert len(intervals(physical))==13 and len(intervals(pdc))==18
assert all(r['finiteSAP']=='0' for r in table('aliases'))
r=table('opportunities');assert r[7]['label']=='G08' and r[7]['robust_24h_lo'] and r[12]['robust_24h_lo'] and not r[11]['robust_24h_lo']
assert all(int(row['frames'])==0 for row in table('ground') if row['name'] in ['G08','G12','G13'])
assert any(row['name']=='G01'and row['order']=='-2' for row in table('ground'))
assert len(table('ground'))==42 and not any('error'in row for row in json.load(open('archive.json')))
rows=table('injection');assert len(rows)==18 and float(rows[1]['fraction_hit'])>.98 and float(rows[13]['fraction_hit'])<.05
assert not any(float(row['fraction_hit'])>.01 for row in rows if row['kind']=='null')
assert len(table('B1'))==43
assert len(binning(*np.loadtxt('B1.csv',skiprows=1,delimiter=',').T)[0])==29
print('Checks passed on 18 quarters, 8 sectors, epoch arithmetic, signed cycles, injection controls, 42 ground windows and 29 RV bins.')
