"""Optional reconstruction from the two local input folders."""
from pathlib import Path
import csv,sys,math,hashlib,collections,statistics
root=Path(sys.argv[1])
target='5628404318169472'
files={}
def rows(path):
    source=root/path
    files[path]=hashlib.sha256(source.read_bytes()).hexdigest()
    with source.open() as f:
        for r in csv.DictReader(f):
            if r.get('source',r.get('source_id'))!=target: yield r
ids={r['source'] for r in rows('infraredmotion/controls.csv')}
color={r['source'] for r in rows('infraredcolor/controlcolor.csv')}
assert target not in ids|color
gaia={r['source_id']:r for r in rows('infraredmotion/gaia.csv') if r['source_id'] in ids}
assert set(gaia)==ids
def key(r): return tuple(r[k] for k in ['source','band','MJDMEAN','FORWARD','flux','dflux','coadd_id'])
coverage={key(r) for r in rows('infraredcolor/unwise.csv') if r['source'] in ids}
phot=collections.defaultdict(list)
raw=0
for r in rows('infraredmotion/unwise.csv'):
    k=r['source']
    if k not in ids:continue
    raw+=1
    if r['primary'].lower() not in ['1','1.0','true']:continue
    f=float(r['flux']);e=float(r['dflux'])
    if min(float(r['qf']),float(r['fracflux']))<=.90 or not f>20*e>0:continue
    g=gaia[k]
    mjd=float(r['MJDMEAN']);dt=(mjd-57388.5)/365.25
    x=(float(r['ra'])-float(g['ra']))*math.cos(math.radians(float(g['dec'])))*3600000-dt*float(g['pmra'])
    y=(float(r['dec'])-float(g['dec']))*3600000-dt*float(g['pmdec'])
    if math.hypot(x,y)>1500:continue
    phot[k,int(r['band'])].append((mjd,int(r['FORWARD']),f,e,x,y,int(key(r) in coverage),r['unwise_detid']))
def same(a,b):return a[1]==b[1] and abs(a[0]-b[0])<=3
output=[]
reasons=collections.Counter()
for k in sorted(ids):
    a,b=sorted(phot[k,1]),sorted(phot[k,2])
    pairs=[]
    for x in a:
        matches=[y for y in b if same(x,y)]
        if len(matches)==1 and sum(same(v,matches[0]) for v in a)==1:pairs.append((x,matches[0]))
    if len(pairs)!=17:reasons['pairs_'+str(len(pairs))]+=1;continue
    if not 5<=sum(x[1] for x,_ in pairs)<=12:reasons['scan']+=1;continue
    if pairs[-1][0][0]-pairs[0][0][0]<7*365.25:reasons['span']+=1;continue
    g=gaia[k]
    for x,y in pairs:output.append([k,g['pmra'],g['pmdec'],int(k in color),*x,*y])
with open('controls.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['source','pmra','pmdec','color_control']+[b+'_'+col for b in ['w1','w2'] for col in 'mjd scan flux e east north color_row id'.split()])
    w.writerows(output)
with open('provenance.txt','w') as f:
    for path,digest in files.items():print(path,digest,file=f)
    print('listed',len(ids),'raw_rows',raw,'color_controls',len(color),'retained',len(output)//17,'excluded',dict(reasons),file=f)
    print('included color table rows',sum(row[10]+row[18] for row in output),'of',2*len(output),file=f)
