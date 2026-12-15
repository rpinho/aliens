from pathlib import Path
import subprocess,json,os,time,sys,hashlib
cache=Path('../../mlc8/cache').resolve()
for check in range(240):
 ready=sum((cache/f'{k}.json').exists()for k in range(72355,72366,2))
 if ready==6:break
 if check%12==0:print(time.asctime(),ready,flush=True)
 time.sleep(5)
else:raise TimeoutError('20 min finite wait for MLc8 data')
for name,target in [('forecast.py','late.json'),('independent.py','late_check.txt')]:
 text=subprocess.check_output([sys.executable,'-B',name,str(cache)])
 Path(target).write_bytes(text)
 print(name,hashlib.sha256(text).hexdigest(),flush=True)
print('ready',flush=True)
