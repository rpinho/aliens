"""Finite offline replay after 18 cache products arrive. Run from src/."""
from pathlib import Path
import subprocess,os,time,json,tempfile,fcntl as filelock
def ready(cache):
    for i in range(18):
        p=cache/str(72331+i*2)
        try:
            if json.loads(p.with_suffix('.json').read_text())['id']!=72331+i*2 or not p.with_suffix('.npy').is_file():return False
        except (FileNotFoundError,json.JSONDecodeError):return False
    return True
def main():
    cache=Path('../../mlc8/cache').resolve()
    for _ in range(1440):
        if ready(cache):break
        time.sleep(10)
    else:raise RuntimeError('four hours elapsed without a full cache')
    with tempfile.TemporaryDirectory()as d:
        subprocess.run(['git','clone','-q','--no-local','.',d],check=True)
        result=[]
        for folder in ['.',d]:
            q=subprocess.run(['sh','verify.sh',str(cache)],cwd=folder,capture_output=True,text=True)
            if q.returncode:print(q.stdout,q.stderr,flush=True);q.check_returncode()
            result.append(q.stdout)
        assert result[0]==result[1] and subprocess.check_output(['git','status','--porcelain'],cwd=d)==b''
        Path('../complete.tmp').write_text(result[0]);Path('../complete.tmp').replace('../complete.log')
        print('fresh replay matched',flush=True)
if __name__=='__main__':
    with open('../wait.lock','w')as f:
        filelock.flock(f,filelock.LOCK_EX|filelock.LOCK_NB)
        main()
