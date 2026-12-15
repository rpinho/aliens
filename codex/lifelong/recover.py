from wideaws import *
def selected(d='../data'):
 h=fits.Header.fromstring((Path(d)/'wide-0-5760.bin').read_bytes(),sep='')
 s=list(csv.DictReader(open('wide.csv')))
 t=(60569-51544.5)/365.25-16
 p=np.array([[float(r['ra'])+float(r['pmra'])*t/3600000/np.cos(np.deg2rad(float(r['dec']))),float(r['dec'])+float(r['pmdec'])*t/3600000]for r in s])
 g=np.array([float(r['phot_g_mean_mag'])for r in s])
 ruwe=np.array([float(r['ruwe']or np.inf)for r in s])
 delta=(p[:,None]-p)*[.905,1.]
 ok=((delta**2).sum(2)<(5/3600)**2).sum(1)==1
 ok&=(g>=14)&(g<19.3)&(ruwe<1.4)&(np.linalg.norm((p-[78.44374,-25.18643])*[.905,1.],axis=1)>.075)
 w=WCS(h);xy=w.all_world2pix(p,0)
 boxes=[w.all_world2pix([[r['ra'],r['dec']]],0)[0]for r in json.load(open('extra.json')) if not r['sha']]
 include=np.any([(np.abs(xy-c)<(.077*36000-36)).all(1)for c in boxes],axis=0)
 use=np.flatnonzero(ok&include&(xy>36).all(1)&(xy<19200-37).all(1))
 return xy,use
if __name__=='__main__':
 xy,use=selected()
 starts=np.unique(np.round(xy[use,1]).astype(int)-35)
 print('recovery',len(starts),flush=True)
 jobs=[(5760+i*76800,71*76800)for i in starts.tolist()]
 with concurrent.futures.ThreadPoolExecutor(4)as pool:meta=list(pool.map(part,jobs))
 Path('full.json').write_text(json.dumps(dict(url=url,header=part((0,5760)),parts=meta),indent=1))
