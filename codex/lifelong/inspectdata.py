from mapfield import *
import json
def write(fn,ans):
 with open(fn,'w')as f:
  w=csv.DictWriter(f,ans[0].keys(),lineterminator='\n');w.writeheader()
  for a in ans:w.writerow({k:(f'{v:.7g}'if isinstance(v,(float,np.floating))else v) for k,v in a.items()})
def check():
 g=list(csv.DictReader(open('gaia.csv')))
 g.sort(key=lambda r:r['source_id']!='2956570141274256512')
 assert g[0]['source_id']=='2956570141274256512'
 dec=float(g[0]['dec']);ra=float(g[0]['ra'])
 scale=np.array([np.cos(np.deg2rad(dec)),1])*3600
 pred=np.array([[15*(5+13/60+r/3600),-25-11/60-s/3600]for r,s in [(46.539,10.82),(46.632,11.37)]])
 pm=np.array([float(g[0][k])for k in ('pmra','pmdec')])/1000
 assert max(abs(np.linalg.norm((pred-[ra,dec])*scale-(2010.16-2016)*pm,axis=1)-[.70,1.69]))<.007
 epoch=(60569-51544.5)/365.25+2000
 sky=np.array([ra,dec])+pm/scale*(epoch-2016)
 cat=[]
 for r in csv.DictReader(open('catalog.csv')):
  q=np.array([float(r['right_ascension']),float(r['declination'])])
  east,north=(q-sky)*scale
  cat.append(dict(source=r['designation'],east=east,north=north,separation=np.hypot(east,north),toW3=np.linalg.norm((q-pred[0])*scale),deblend=r['deblended_flag'],quality=r['det_quality_flag']))
 write('neighbors.csv',cat)
 assert sum(x['separation']<4 for x in cat)==1
 data=np.load('native.npz')
 out=[]
 for pair in json.load(open('ranges.json')):
  if pair is None:continue
  i=pair[0]['i']
  h,dq=[fits.Header.fromstring(Path(f'headers/{i}{k}.hdr').read_text())for k in ('SCI','DQ')]
  assert h['EXTNAME'].split('.')[0]==dq['EXTNAME'].split('.')[0]
  assert h['CTYPE1']=='RA---TPV'
  w=WCS(h)
  p=w.all_world2pix([sky,*pred],0)
  assert abs(p[0]-w.all_world2pix([[78.4438324,-25.186575]],0)[0]).max()<.04
  p=p-np.round(p[0])+33
  mask=data[f'{i}DQ'].astype(np.int64)+dq.get('BZERO',0)
  b=rows[i]['filter']
  if b!='VIS':
   assert 'FLAT_'+b[-1]+'_' in h['FLTCAL']
   assert mask[33,33]&(1<<dq['MSK_FLAG_SATUR'])
  out.append(dict(i=i,filter=b,exposure=rows[i]['t_exptime'],core_flag=mask[33,33],W3_flag=mask[round(p[1,1]),round(p[1,0])],W4_flag=mask[round(p[2,1]),round(p[2,0])],core=data[f'{i}SCI'][33,33]))
 assert len(out)==11
 write('native.csv',out)
 sets={}
 for r in json.load(open('indiv.json')):
  if r['sha']:sets.setdefault(r['sha'],[]).append(rows[r['i']]['filter'])
 assert len(sets)==3 and all(len(set(b))>1 for b in sets.values())
 return g
if __name__=='__main__':check()
