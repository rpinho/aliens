"""Recompute frozen primary statistic with a second implementation."""
from math import expm1, log10, dist, isclose, isfinite
from statistics import median
from collections import defaultdict,Counter
from pathlib import Path
import csv,json
def rows(path):
    with open(path) as f:return list(csv.DictReader(f))
Gaia={r['source_id']:r for p in ['target_reference.csv','validation_gaia.csv'] for r in rows(p)}
def loc(k):
    r=Gaia[k];mag=float(r['phot_g_mean_mag'])
    return (float(r['bp_rp'])/.18,mag/2,(mag-5*log10(1000/float(r['parallax']))+5)/3)
def eligible(path):
    stars=defaultdict(lambda:defaultdict(list))
    for row in rows(path):stars[row['source']][int(row['detector'])].append(row)
    keep={}
    for k,d in stars.items():
        if sorted(d)!=[3,4,5,6]:continue
        valid=True
        for exposures in d.values():
            counts=Counter((float(r['mjd'])>=61000)+(float(r['mjd'])>=61200) for r in exposures)
            valid &= len(exposures)>=8 and sum(v>=3 for v in counts.values())>=2 and median(float(r['peak_snr'])for r in exposures)>=12
        if valid:keep[k]=d
    return keep
def ratios(d,method):
    f=[]
    for b in [3,4,5,6]:
        normalized=[]
        for v in d[b]:
            w=float(v['wavelength'])
            normalized.append(float(v[method])*w**3*expm1(14387.76877/(w*4500)))
        f.append(median(normalized))
    return [v/f[0]for v in f[1:]]
def verify(prefix,refs,objects):
    got={(r['source'],r['mode']):r for r in rows(prefix+'_photometry.csv') if r['normalization_K']=='4500' and r['season']=='0' and r['color_only']=='0'}
    checked=set()
    for k in objects:
        if not .85<=float(Gaia[k]['bp_rp'])<=1.85:continue
        peers=sorted([(dist(loc(k),loc(u)),u)for u in refs if u!=k])[:12]
        if len(peers)<8 or sum(abs(loc(u)[0]-loc(k)[0])*.18<=.3 for _,u in peers)<6:continue
        for m in ['epsf','aperture']:
            a=ratios(objects[k],m);pairs=[ratios(refs[u],m) for _,u in peers]
            q=[val/median(p[i]for p in pairs) for i,val in enumerate(a)]
            r=got[k,m];checked.add((k,m))
            assert all(isclose(float(r['D'+str(i+4)+'_D3']),v,rel_tol=2e-9)for i,v in enumerate(q))
            assert bool(int(r['positive']))==(q[1]>1.18 and q[2]>1.35)
    assert checked and checked==set(got)
    print(prefix,len(checked),'color vectors independently verified')
refs=eligible('field.csv')
assert '5628404318169472' not in refs
verify('control',refs,refs)
if Path('object.csv').exists():
    assert json.loads(Path('decision.json').read_text())['open']
    assert json.loads(Path('render.json').read_text())['open']
    verify('holdout',refs,eligible('object.csv'))
