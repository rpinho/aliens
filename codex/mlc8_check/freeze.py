from pathlib import Path
import sys, hashlib,json
c=Path(sys.argv[1])/'cache'
paths={}
for p in sorted(c.iterdir()):
    if '.h5.' in p.name and p.stat().st_size==int(p.name.split('.')[-1]) or p.suffix in ('.npy','.json'):
        paths[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
Path('frozen.json').write_text(json.dumps(paths,indent=2)+'\n')
