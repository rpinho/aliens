from source import *
times=[dt.datetime(y,m,d)for y,m,d in [(2016,11,1),(2022,7,4)]]
a=[]
for t in times:a+=query((t,t+dt.timedelta(days=3)))
Path('other.json').write_text(json.dumps(strip(a),indent=1))
import collections
print(collections.Counter((r['DATE_OBS'][:10],r['INSTRUME'],r['FILTER'])for r in a))
