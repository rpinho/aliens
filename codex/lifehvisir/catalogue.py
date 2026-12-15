import csv, hashlib, io, subprocess, tarfile
from pathlib import Path
from astropy.io import fits
from astropy.coordinates import SkyCoord
import numpy as np
s=Path('../static')
kit=s/'kit.tar.gz'
assert subprocess.check_output(['cksum',str(kit)]).split()[:2]==[b'2578177092',b'62198461']==(s/'kit.cksum').read_bytes().split()[:2]
assert hashlib.sha256(kit.read_bytes()).hexdigest()=='0dd8b4b67494156b342f60262b817cec3bbda019a27d1b4e690a2f1655f6bbf3'
with tarfile.open(kit)as f:
    with tarfile.open(fileobj=f.extractfile('visir-kit-4.6.5-6/visir-calib-4.6.5.tar.gz'))as pack:
        b=pack.extractfile('visir-calib-4.6.5/cal/ima_std_star_cat.fits').read()
assert hashlib.sha256(b).hexdigest()=='059afc10d8537a5bc0188ffd676348431232a8ce3a6c7c126714e0a16929a730'
dest=s/'ima_std_star_cat.fits'
if not dest.exists():dest.write_bytes(b)
assert dest.read_bytes()==b
def sex(x):
    v=abs(x)
    return np.sign(x)*(int(v//10000)+int(v%10000//100)/60+v%100/3600)
with fits.open(io.BytesIO(b))as cat:
    cat.verify('exception')
    assert cat[0].header['ESO PRO CATG']=='IMG_STD_CATALOG'
    tab=cat[1].data
    assert len(tab)==426
    pos=SkyCoord(tab['RA'],tab['DEC'],unit='deg')
    out=[]
    for row in csv.DictReader(open('standard.csv')):
        payload=subprocess.check_output(['gzip','-dc','../raw/'+row['file']])
        h=fits.getheader(io.BytesIO(payload))
        hd=h['ESO OBS TARG NAME']
        coord=SkyCoord(15*sex(h['ESO TEL TARG ALPHA']),sex(h['ESO TEL TARG DELTA']),unit='deg')
        sep=pos.separation(coord).arcsec
        near=int(np.argmin(sep))
        assert tab['STARS'][near]=='HD'+str(int(hd[2:])) and sum(sep<60)==1 and sep[near]<2, (hd,sep[near])
        out.append([row['file'],hd,tab['STARS'][near],tab['SP_TYPE'][near],tab['B10_7'][near],round(float(sep[near]),4)])
    with open('models.csv','w')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['file','label','model','spectral_type','B10_7_Jy','tel_target_minus_model_arcsec'])
        w.writerows(out)
    print(*out[::2],sep='\n')
with tarfile.open(kit)as f:
    with tarfile.open(fileobj=f.extractfile('visir-kit-4.6.5-6/visir-calib-4.6.5.tar.gz'))as pack:
        b=pack.extractfile('visir-calib-4.6.5/cal/visir_bpm.fits').read()
assert hashlib.sha256(b).hexdigest()=='847cf4247a24ed09db0d3fbe50042cd63be8cd09ac7e67c061aad3467df9dfbe'
dest=s/'visir_bpm.fits'
if not dest.exists():dest.write_bytes(b)
assert dest.read_bytes()==b
with fits.open(io.BytesIO(b))as bpm:
    bpm.verify('exception')
    flag=bpm['BPM_AQU_IMG'].data
    assert flag.shape==(1024,1024) and set(np.unique(flag))=={0,1}
    print('BPM_AQU_IMG nonzero, full and candidate crop',flag.sum(),flag[256:768,:].sum())
