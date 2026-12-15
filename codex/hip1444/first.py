from header import *
from catalog import a
x=header(a[0])
h=x['header'];df=h['foff']*1e6
ctr=round((1412485550.-h['fch1']*1e6)/df/512)*512
print(h['foff'],h['tsamp'],h['tstart'],x['shape'],ctr,ctr*df+h['fch1']*1e6-1412485550.)
Path('first.json').write_text(json.dumps(x,indent=1)+'\n')
