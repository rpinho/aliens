from metric import *
from gather import dates
def checks():
 q=json.load(open('files.json'));f=list(csv.DictReader(open('selected.csv')))
 assert len(q)==len(f)==311
 assert len(set(col('id',str)))==len(q)
 assert set(col('id',int))==set(t['id']for t in q)
 assert max(abs(time-np.array([float(r['offset'])for r in f])))<.00001
 assert sum(event)==12 and sum(clean[event,0])==12
 assert len(set(day[event]))==1 and np.min(abs(time[~event]))>1.5
 assert np.allclose(template(np.flatnonzero(event&(cam=='kb27'))),-2.5*np.log10(.989))
 for c,b in product(['kb27','kb29'],['rp','B']):
  idx=(cam==c)&(band==b)
  x=data_for(idx,7)
  v,d,*_=calibrated(x,day[idx],event[idx],'all')
  x[event[idx],0]+=.012
  check=calibrated(x,day[idx],event[idx],'all')[1]
  assert np.isclose(check[0]-d[0],.012)
  assert np.allclose(d[1:],check[1:],equal_nan=True)
  assert len(set(day[idx&~event]))==30
 print('12 matched event frames and 299 reference frames across two sites and two filters')
if __name__=='__main__':checks()
