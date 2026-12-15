from fit import *
from fetch import parse
import re
from urllib.parse import parse_qs,urlsplit
def main():
 names='manifest.json checkmanifest.json baseline.csv center.csv baa.csv baad.html irsa.html resolve.json summary.json patrol.csv tess15.fits'.split()
 write('hashes.csv',[dict(file=q,sha256=hashlib.sha256((folder/q).read_bytes()).hexdigest())for q in names])
 allrows=read(folder/'center.csv')+read(folder/'baseline.csv')
 for log in names[:2]:
  for r in json.loads((folder/log).read_text()):
   path=folder/r['path']
   assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha']
   assert path.name==hashlib.sha256(r['url'].encode()).hexdigest()[:20]+'.html'
   q=parse_qs(urlsplit(r['url']).query)
   def day(s):return Time(s,scale='utc').jd if '-'in s else float(s)
   lo,hi=map(day,[q['start_date'][0],q['end_date'][0]])
   rows=sorted(list(x.values())[1:]for x in allrows if lo<=float(x['jd'])<hi and x['observer']in q.get('observer',[x['observer']]))
   assert len(rows)==r['n'],(q,len(rows),r['n'])
   if len(rows)<=25:assert rows==sorted(x[1:]for x in parse(path))
 ztf=np.array([float(t)for t in re.findall(r'\b245976[34567]\.\d+',(folder/'irsa.html').read_text())])
 baa=np.array([float(r['Julian Date'])for r in read(folder/'baa.csv')])
 assert len(ztf)==4 and len(baa)==100 and np.min(baa)>2459774
 h=(folder/'baad.html').read_text().split('<tr><td>2022</td>')[1].split('</tr>')[0]
 assert int(re.findall('<td>([0-9,]+)</td>',h)[7])==len(baa)
 p,t,ok=patrol()
 release=json.loads((folder/'summary.json').read_text())
 live=json.loads(next(l[7:] for l in open(folder/'patrol.csv')if l.startswith('# live:')))
 n=release['n_epochs_g']+release['n_epochs_V']
 assert n==3967 and len(p)==n+live['rows'] and ok.sum()==2762
 assert min(abs(bjd(ztf)-target))>.514
 x=t[ok]-target
 assert (abs(x)<.514).sum()==3 and (abs(x)<.4515).sum()==0
 assert shift(target).startswith('2022-07-04T18:30')
 assert shape(.43751,21)==0 and np.isclose(shape(.23,21),-2.5*np.log10(1-.011))
 assert sum(abs(x)<.4515 for x,jd,w,b,m,e in data())==3
 print('inputs verified, ZTF closest in h',min(abs(bjd(ztf)-target))*24)
if __name__=='__main__':main()
