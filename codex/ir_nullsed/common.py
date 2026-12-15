from pathlib import Path
from collections import defaultdict
import csv,json,sys
import numpy as np
def rows(path):
    with open(path)as f:return list(csv.DictReader(f))
def write(path,header,data):
    with open(path,'w')as f:
        h=csv.writer(f,lineterminator='\n');h.writerow(header.split())
        for row in data:h.writerow([f'{v:.9g}' if isinstance(v,(float,np.floating))else v for v in row])
ID='5628404318169472'
G={r['source_id']:r for p in ['validation_gaia.csv','target_reference.csv']for r in rows(p)}
catalog={f:rows('raw/'+f+'.csv')for f in ['twomass','allwise']}
xy={f:np.array([[float(r['ra']),float(r['dec'])]for r in v])for f,v in catalog.items()}
def match(k,f):
    g=G[k];pos=np.array([float(g['ra']),float(g['dec'])])
    fac=np.array([np.cos(np.deg2rad(pos[1])),1])*3600
    v=np.array([float(g['pmra']),float(g['pmdec'])])/1000
    sep=np.linalg.norm((xy[f]-pos)*fac-v*((2000 if f=='twomass'else 2010.5)-2016.),axis=1)
    if sum(sep<=1.5)!=1:return None
    r=catalog[f][np.argmin(sep)]
    if f=='twomass'and (r['ph_qual']!='AAA'or r['cc_flg']!='000'):return None
    if f=='allwise'and (not r['w2snr']or float(r['w2snr'])<10 or r['cc_flags'][1]!='0'):return None
    return dict(r,sep=sep.min())
def observations(hold):
    data=defaultdict(lambda:defaultdict(list))
    for r in rows('object.csv' if hold else 'field.csv'):
        k=r['source'];assert (k==ID)==hold
        g=G[k]
        if not .85<=float(g['bp_rp'])<=1.85 or float(g['parallax'])<=0:continue
        t=float(r['mjd']);s=1 if t<61000 else 2 if t<61200 else 3
        data[k][int(r['detector'])].append([*[float(r[x])for x in ('wavelength','epsf','aperture','peak_snr')],s])
    out={}
    for k,groups in data.items():
        a={d:np.array(z)for d,z in groups.items()}
        if len(a)!=4 or any(len(b)<8 or np.median(b[:,3])<12 or sum(np.bincount(b[:,4].astype(int))>=3)<2 for b in a.values()):continue
        out[k]=a
    return out
W,*A=np.loadtxt('g23.csv',delimiter=',').T
RV=np.array([2.3,3.1,4.,5.,5.6])
E=np.r_[np.arange(15)*.025,np.arange(4,31)*.1]
law=np.array(A)
def factors(w,ext=False):
    eb=E if ext else E[:15]
    return np.array([np.interp(w,W,a)*r for a,r in zip(law,RV)])[:,None,:]*eb[None,:,None]
def bb(w,t):
    return np.asarray(w,dtype=float)**(-3)/np.expm1(14387.76877/np.asarray(w)/t)
def permitted(name):
    return json.loads(Path(name+'.json').read_text())['open']
