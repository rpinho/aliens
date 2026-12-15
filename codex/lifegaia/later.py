from gaialink import *
import time,datetime as dt,subprocess,sys
def poll():
 for pause in (300,600,1200,1800,3600,7200):
  time.sleep(pause)
  if Path('star.bin').exists():return
  print(dt.datetime.now(dt.timezone.utc).isoformat(),flush=True)
  try:
   download('star','2081900940499099136')
   if Path('star.bin').exists():
    v=Path('star.bin').read_bytes()
    assert v.startswith((b'SIMPLE',b'PK',b'\x1f\x8b'))
    print('received target',len(v),hashlib.sha256(v).hexdigest(),flush=True)
    subprocess.run([sys.executable,'-B','controls.py'],timeout=180,check=True)
    return
  except Exception as e:print(type(e).__name__,flush=True)
if __name__=='__main__':poll()
