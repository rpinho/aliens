from input import *
from astropy.io import fits
def main():
 a=json.load(open('raw.json'));q=json.load(open('far.json'))
 assert [j for j,x in enumerate(a)if not x['cached']]==[1,3]
 assert [x['obs_id']for x in q]==[a[j]['obs_id']for j in [1,3,5,7]]
 old={x['obs_id']:x for x in json.load(open('longer.json'))if x['d']==3}
 links={x['obs_id']:x for x in json.load(open('d6.json'))}
 for k,r in enumerate(a):
  if r['cached']:
   source=links if k>=4 else old
   assert source[r['obs_id']]['sha256']==r['sha256']
  else:assert r['obs_id']not in old
 z=[fits.getheader(folder/r['file'],'IMAGE')['MJD-AVG']for r in a]
 assert np.max(abs(np.array(z[:4])-z[4:]))*86400<.002
 assert np.allclose(np.diff(z[:4])*86400,128.93,atol=.03)
 assert not set(np.load('validation.npz')['keys'])&set(np.load('controls.npz')['keys'])
 assert Path('gate.txt').read_text().strip()=='False'
 assert Path('revised.txt').read_text().strip()=='True'
 records=read('models.csv');assert len(records)==20
 oldcase=next(r for r in records if r['method']=='aperture' and r['frames']=='3'and float(r['factor'])==1.25)
 assert abs(float(oldcase['lower'])-.53477255)<1e-7 and abs(float(oldcase['upper'])-.56695931)<1e-7
 assert np.isclose((z[2]-z[1])*86400,128.93,atol=.03)
 print('acquisition, timing, holdout separation and central bound checked')
if __name__=='__main__':main()
