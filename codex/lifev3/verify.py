from models import *
def main():
 files=[p for p in sorted(folder.iterdir())if p.is_file()and p.suffix in ['.fits','.csv','.json']]
 write('inputs.csv',[dict(filename=p.name,sha=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files])
 assert len(read('selected.csv'))==15 and all((folder/(i['id']+'.json')).exists()for i in read('selected.csv'))
 for sel in read('selected.csv'):
  i=sel['id']
  h=json.loads((folder/(i+'.json')).read_text())['matches']
  if len(h)==1 and h[0]['quality']=='unique':
   assert (folder/(i+'.csv')).exists()
   q=json.loads((folder/(i+'-summary.json')).read_text())
   assert q['star_id']==h[0]['star_id'] and len(phot(i))==q['n_epochs_g']+q['n_epochs_V']
 assert [i['id']for i in choose()]==[r['id']for r in read('selected.csv')]
 assert (folder/'data-stars.html').exists()
 assert 'is the Barycentric Julian Date' in (folder/'data-stars.html').read_text()
 print('retained',len(matches()[0])-1)
 assert len(matches()[0])>=5
 for name in spec:
  x,d,m,e=windows(name,20)
  event=abs(x)<.4375+spec[name][1]
  q=abs(x)>1.7
  assert not (q&event).any()
  assert len(np.unique(d[event]))==1
  if name in ['Gminus','Gplus']:
   assert np.allclose(models(x[event],name)[0],-2.5*np.log10(.989))
 assert len(read('main.csv'))==35
if __name__=='__main__':main()
