from fetch import *
places=[(78.44374+.081*i,-25.18643+.016+.081*j) for i in [-1,1]for j in [-1,1]]
def field(n):
 ra,dec=places[n];dest=Path(f'../data/V{n}.fits')
 v=next(r for r in csv.DictReader(open('mosaic.csv'))if r['filter']=='VIS')
 url=v['cutout_access_url']+f'&POS=CIRCLE,{ra:.6f},{dec:.6f},0.077'
 if not dest.exists():
  for trial in range(2):
   try:
    r=requests.get(url,timeout=135)
    print(n,r.status_code,len(r.content),r.content[:45],flush=True)
    if r.content.startswith(b'SIMPLE'):
     dest.write_bytes(r.content);break
   except Exception as err:print(err,flush=True)
 return dict(i=n,ra=ra,dec=dec,url=url,sha=hashlib.sha256(dest.read_bytes()).hexdigest()if dest.exists()else None)
if __name__=='__main__':
 q="""SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',78.44374,-25.18643,0.26)) AND phot_g_mean_mag<19.3 AND pmra IS NOT NULL"""
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=65);print(r.status_code,len(r.content));r.raise_for_status();Path('wide.csv').write_bytes(r.content)
 with concurrent.futures.ThreadPoolExecutor(2)as pool:out=list(pool.map(field,range(4)))
 Path('extra.json').write_text(json.dumps(out,indent=1))
