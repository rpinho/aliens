"""HTTP partial reads of coadd FITS. Verify TARGETID directly, skip unrelated rows."""
from io import BytesIO
from astropy.io import fits
import numpy as np
from get import raw,urls,subprocess,concurrent,csv,Path
def collect(r):
    hp=r['hp'];fn=raw/f'coadd{hp}.npz'
    url=next(urls(r,['coadd']))
    def chunk(start,n):
        p=raw/f'{hp}_{start}_{n}.part'
        if not p.exists():
            out=subprocess.check_output(['curl','-fsSL','--max-time','60','--retry','2','--max-filesize',str(n),'-r',f'{start}-{start+n-1}',url])
            assert len(out)==n
            p.write_bytes(out)
        return p.read_bytes()
    result={};at=0;target=None;nt=None
    while len(result)<15:
        n=28800 if at==0 else 57600 if target is None else 11520
        s=BytesIO(chunk(at,n))
        h=fits.Header.fromfile(s)
        name=h.get('EXTNAME','primary')
        offset=at+s.tell();length=abs(h['BITPIX'])//8*int(np.prod([h['NAXIS'+str(k+1)] for k in range(h['NAXIS'])])) if h['NAXIS'] else 0
        at=offset+((length+h.get('PCOUNT',0)+2879)//2880)*2880
        if name=='FIBERMAP':
            assert h['TTYPE1']=='TARGETID' and h['TFORM1']=='K'
            nt=h['NAXIS2']
            a=chunk(offset,length)
            i=np.frombuffer(a,dtype='u1').reshape(nt,-1)[:,:8].copy().view('>i8').ravel()
            target,=np.where(i==int(r['target']))[0]
            continue
        if '_' not in name or name.split('_')[0] not in ('B','R','Z'):continue
        band,field=name.split('_',1)
        if field not in ['FLUX','IVAR','MASK','WAVELENGTH','RESOLUTION']:continue
        idx=0;shape=[h['NAXIS'+str(k+1)] for k in range(h['NAXIS'])][::-1]
        if field!='WAVELENGTH':
            assert shape.pop(0)==nt
            length//=nt;idx=int(target)*length
        a=chunk(offset+idx,length)
        z=np.frombuffer(a,dtype={-64:'>f8',-32:'>f4',32:'>i4',64:'>i8'}[h['BITPIX']]).reshape(shape)
        result[name]=z.astype(float)*h.get('BSCALE',1)+h.get('BZERO',0)
        print(hp,name,z.shape,flush=True)
    np.savez_compressed(fn,**result)
if __name__=='__main__':
 with open('targets.csv') as f:rows=list({r['target']:r for r in csv.DictReader(f)}.values())
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(collect,rows))
