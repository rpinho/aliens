from obs import *
from xml.etree import ElementTree as ET
import json,re,datetime,itertools
from collections import Counter
import numpy as np
def read(k):
 return list(csv.DictReader(open('raw/'+k)))
def tap():
 for path in Path('raw').glob('*.json'):
  d=json.loads(path.read_text())
  if 'sha256' in d:assert hashlib.sha256(path.with_suffix('').read_bytes()).hexdigest()==d['sha256']
 ids=lambda rows:set(x['dp_id']for x in rows)
 science={r['file'].removesuffix('.fits.Z')for r in manifest('manifest')}
 stds={r['file'].removesuffix('.fits.Z')for r in manifest()}
 a,b,c,d=[read(s)for s in ['ut2','ist','ob','program']]
 assert ids(b)==ids([s for s in a if s['instrument']=='VISIR'])
 assert all(not any(z['dp_cat']=='ACQUISITION'for z in v) for v in [a,b,c,d])
 for t in [a,b,c,d]:assert science==ids([s for s in t if s['ob_id']=='4013787'])
 assert science==set(re.findall('VISIR.2024-10-22T[0-9:.]+',Path('raw/nl3').read_text()))
 assert not any('guide' in x['column_name'] for x in read('viscols'))
 link=[[e.text for e in f]for f in ET.parse('raw/cal3').findall('.//{*}TR')]
 assert {s[1].rsplit('/',1)[1]for s in link if s[8]=='IM_CAL_PHOT'}==stds
 assert {s[1].rsplit('/',1)[1]for s in link if s[8]=='IM_OBS_CHO_NOD_JIT'}==science
 assert all(z['tpl_seqno']=='2' for z in a if z['ob_id']=='4013787')
 assert all(z['ob_tplno']=='2' for z in b if z['ob_id']=='4013787')
 assert next(s[1]for s in link if s[8]=='IMG_STD_CATALOG')==json.loads(Path('raw/imcat.json').read_text())['url']
 imcat=fits.open('raw/imcat')[1].data
 refs={int(r[0].lstrip('HD0')):r['B10_7'] for r in imcat if r[0].startswith('HD')}
 np.testing.assert_allclose([refs[z]for z in [188603,9692,12524]],[12.15258,4.26994,10.00419],atol=.0001)
 print('calSelector reference flux cross-check',*[refs[z]for z in [188603,9692,12524]])
 print('dbo.raw all UT2/VISIR, ist.visir, matched four OBs all dates, program',*map(len,[a,b,c,d]))
 print('science',len(science),'nominal pixel scale 0.0453 confirmed', '0.0453' in Path('raw/nl3').read_text())
 print('associations',Counter(s[8]for s in link))
 print('positive-control MoveToPixel acquisitions',sum(int(v['nobs'])for v in read('acqcontrol')if 'MoveToPixel'in v['tpl_id']))
 print('zero images in listed archive searches with ACQUISITION category')
def sex(s):
 a=abs(s)
 return np.sign(s)*(a//10000+(a%10000//100)/60+a%100/3600)
def delta(a,b):
 scale=np.cos(np.deg2rad(b[1]))
 return np.multiply(np.subtract(a,b),[3600*scale,3600])
def gaia(ref):
 ids=read('gavo')
 assert len(ids)==7
 matches=[]
 for r in ids:
  pos=[float(r[z])for z in ('ra','dec')]
  dr=delta(pos,ref)+np.array([float(r[z])for z in ('pmra','pmdec')])*.00881
  if np.linalg.norm(dr)<10:matches.append((r,dr))
 assert len(matches)==1
 return matches[0]
def inputs():
 sh=manifest()
 gds=[];corr=[]
 for i,rr in enumerate([sh[0:2],sh[2:4],sh[4:6],manifest('manifest')[:2]]):
  a,b=[load(r)[0].header for r in rr]
  assert [a['ESO SEQ NODPOS'],b['ESO SEQ NODPOS']]==['A','B']
  guide=[a['ESO ADA GUID '+s]for s in ['RA','DEC']]
  assert a['ESO ADA GUID STATUS']=='ON'
  g,gd=gaia(guide);gds.append(gd)
  assert np.linalg.norm(delta(guide,[a['RA'],a['DEC']]))>60
  aa=np.array([15*sex(a['ESO TEL TARG ALPHA']),sex(a['ESO TEL TARG DELTA'])])
  pm=np.array([a['ESO TEL TARG PMA'],a['ESO TEL TARG PMD']])
  axis=np.mean([[h['RA'],h['DEC']]for h in [a,b]],axis=0)
  offset=np.array([0,a['ESO TEL CHOP THROW']/2])
  co=delta(aa,axis)+pm*24.81-offset
  print('block',i,'guide distance arcsec',np.round(np.linalg.norm(delta(guide,axis)),2),'guide delta tangent',np.round(gd,4),'command-axis center',np.round(co,4))
  if i<3:
   gs,dr=gaia(axis)
   corr.append([co,dr-offset])
   print('standard minus corrected pointing',np.round(dr-offset,4),'difference Gaia-command',np.round(dr-co-offset,4))
  for key,r in [('guid'+str(i),g)]+([('std'+str(i),gs)]if i<3 else []):
   if json.loads(Path(f'raw/{key}.json').read_text())['status']==200:
    ref=read(key)[0]
    assert ref['source_id']==r['source_id'] and abs(float(ref['ra'])-float(r['ra']))<1e-7
 return np.array(gds),np.array(corr)
def residuals(obs,offset):
 # Pixel displacement per field in tangent arcsec, east = -detector x
 adj=obs-offset
 ref=(adj.sum(axis=0)-adj)/(len(adj)-1)
 return np.linalg.norm(adj-ref,axis=1)
def test():
 gds,corr=inputs()
 b=np.genfromtxt('beams.csv',names=True,delimiter=',',dtype=None,encoding='utf8')
 xy=np.stack([b['x'],b['y']],axis=1).reshape(3,4,2).mean(1)
 obs=(xy-xy.mean(0))*np.array([-.0453,.0453])
 gd=gds[:3]; co=corr[:,0];real=corr[:,1]; zero=0*gd
 print('holdout errors (arcsec) and RMS')
 for name,v in [('fixed',zero),('guide',-gd),('command',co),('gaia command',real),('guide + command',co-gd),('guide + Gaia',real-gd),('wrong guide sign',real+gd)]:
  err=residuals(obs,v)
  print(name,np.round(err,4),round(np.mean(err**2)**.5,4))
  assert np.max(err)>.5
 perms=list(itertools.permutations(range(3)))
 a=[np.mean(residuals(obs,real-gd[list(p)])**2)**.5 for p in perms]
 print('six guide assignments rms',np.round(a,4))
 # Two unrelated algorithms for all held-out errors
 v=real-gd
 refpred=np.array([np.mean([obs[j]-v[j]for j in range(3)if j!=i],0)+v[i]for i in range(3)])
 np.testing.assert_allclose(residuals(obs,v),np.linalg.norm(obs-refpred,axis=1))
 rng=np.random.default_rng(2026)
 n=3000
 good=bad=0
 for _ in range(n):
  data=rng.normal(size=(3,2))
  data-=data.mean(0);data/=np.max(np.linalg.norm(data,axis=1))
  shift=rng.normal(size=2)
  pos=data+shift+rng.normal(0,.025,(3,2))
  good+=int(np.max(residuals(pos,data))<.5)
  bad+=int(np.max(residuals(pos,-data))<.5)
 print('synthetic anchored success',good,'wrong sign false accept',bad,'of',n)
 assert good==n and bad==0
if __name__=='__main__':tap();test()
