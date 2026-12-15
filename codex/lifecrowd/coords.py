from discover import *
def coordinates():
 u='https://tess.mit.edu/wp-content/uploads/all_targets_S015_v1.csv'
 r=requests.get(u,timeout=40)
 print('tess',r.status_code,len(r.content),r.content[:500],flush=True);r.raise_for_status();Path('../tesslist.csv').write_bytes(r.content)
if __name__=='__main__':coordinates()
def matched():
 a=list(csv.DictReader(r for r in open('../tesslist.csv') if not r.startswith('#')))
 sky=SkyCoord([float(r['RA'])for r in a],[float(r['Dec'])for r in a],unit='deg')
 d=sky.separation(SkyCoord(301.564386,44.456886,unit='deg')).deg
 items=[dict(a[j],distance=d[j]) for j in d.argsort() if d[j]<1 and a[j]['Camera']=='2' and a[j]['CCD']=='3']
 Path('tessmatch.json').write_text(json.dumps(items[:101],indent=1))
 print(len(items),items[:3])
if __name__=='__main__':matched()
