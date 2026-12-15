"""Reproduce the first insufficient-sample result without any target data."""
import subprocess,sys,tempfile,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(dir=root) as tmp:
    t=Path(tmp)
    for f in ['controls.npz','gaia.csv','images.json']:shutil.copy(root/f,t/f)
    for f in ['gates.py','test.py','measure.py']:shutil.copy(root/'original'/f,t/f)
    for args in [['test.py'],['measure.py','controls'],['gates.py']]:subprocess.run([sys.executable,'-B',*args],cwd=t,check=True)
    for f in ['controls.csv','control_visits.csv','control_endpoints.csv','mock.csv','resampling.csv']:
        assert (root/'original'/f).read_bytes()==(t/f).read_bytes()
print('Original gate failure reproduced.')
