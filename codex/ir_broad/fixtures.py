"""Independent planted truth across the full analog pipeline, offline and no target."""
import os,tempfile
from pathlib import Path
from continuum import *
def fixture():
    # Replace measurement streams with exact stars at different flux scales.
    keys=[k for k in REF if 1.05<obs_color(k)<1.6][:80]
    assert len(keys)==80 and ID not in keys
    with tempfile.TemporaryDirectory(dir='..') as d:
        orig=os.getcwd()
        try:
            os.chdir(d)
            for depressed in [False,True]:
                rows=[]
                for idx,key in enumerate(keys):
                    for det in BANDS:
                        for image,wave in enumerate(np.linspace(*RANGES[det],12)):
                            factor=.7 if depressed and det==3 and idx%5==0 else 1.
                            f=bb(wave,4500)*factor*(2+idx)
                            rows.append([key,det,image,[60901,61065,61250][image//4],wave,f,3*f,25])
                write('field.csv','source detector frame mjd wavelength epsf aperture peak_snr',rows)
                refs,out,denom=evaluate(False)
                assert len(out)>=50
                for k,a in out.items():
                    np.testing.assert_allclose(a,1/.7 if depressed and keys.index(k)%5==0 else 1.,atol=1e-8)
                assert stress(refs,out,denom)!=depressed
        finally:os.chdir(orig)
if __name__=='__main__':fixture()
