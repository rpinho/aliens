"""Independent unit arithmetic, no network."""
from pathlib import Path
from decimal import Decimal as D
import json,hashlib,random
def get(name):
    return json.loads(Path('input',f'{name}.json').read_text(),parse_float=D)
for item in Path('SHA').read_text().splitlines():
    digest,name=item.split()
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
a=get(72343)['header']
base=a['fch1']*10**6
df=a['foff']*10**6
dt=a['tsamp']
def hz(i):return base+i*df
def channel(x):return round((x-base)/df)
def seconds(mjd):return (mjd-57543)*86400
def advance(f,s,t):return f+s*t
rng=random.Random(882)
for i in range(2048):
    k=rng.randrange(318230528)
    assert channel(hz(k)+D(str(rng.uniform(-.499,.499)))*df)==k
    assert channel(hz(k)+D(str(rng.uniform(.501,1.499)))*df)==k+1
    t=D(rng.randrange(20000));rate=D(rng.randrange(-300,301))/1000
    assert advance(advance(hz(k),rate,t),rate,-t)==hz(k)
print('2048 channel recoveries, shifted offsets and epoch reversals')
assert df<0 and channel(1724970630)==70992297
expected=['HIP47513','HIP46367','HIP47513','HIP46447','HIP47513','HIP46454','HIP62207','HIP61072','HIP62207','HIP61074','HIP62207','HIP61114']
heads=[get(72331+2*i)['header']for i in range(12)]
assert [h['source_name']for h in heads]==expected
stamps=[round(seconds(h['tstart']))for h in heads]
assert all(abs(seconds(h['tstart'])-s)<D('.001')for h,s in zip(heads,stamps))
assert stamps[6]==8647
print('start seconds',stamps)
assert abs(seconds(D('57543.10008101852'))-stamps[6])<D('.001')
print('MJD offsets relative seconds',[(m,seconds(D(m))-8647) for m in ['57543.10165','57543.1000','57543.10008101852']])
print('channel spacing Hz',df,'half bin',abs(df/2),'scan duration s',16*dt)
print('band center at 70991616',hz(70991616))
assert abs(hz(70991616)-1724972561)<1
for i,f in [(70993664,D('1724966754.2895193')),(70989568,D('1724978368.5115212'))]:
    assert abs(hz(i)-f)<D('.001')
print('nearest label bin',hz(70992297),'1725 MHz outside top of cutout by Hz',1725000000-hz(70992297-8192))
f0=D('1724970630');rate=D('.138')
on=[D(hz(70992297+k)) for k in (-7,-46,-84)]
assert all(abs(f-g)<D('.001')for f,g in zip(on,get('interim')['frequency']))
for f,s in zip(on,stamps[6::2]):
    print('peak',float(f),'Hz, error at mid Hz',float(f-advance(f0,rate,s-8647+8*dt)),'opposite sign error',float(f-advance(f0,D('-.126'),s-8647+8*dt)))
for ref in [0,dt/2,dt*8,-7]:
    err=on[0]-advance(f0,rate,dt*8-ref)
    print('reference offset s',ref,'first peak residual Hz',err)
print('One-second rounding shifts by',rate/abs(df),'bins')
print('Predicted first midpoint',advance(f0,rate,8*dt),'local estimate start',on[0]-8*dt*rate)
print('Early-only predicted start',hz(70992297)+D('-6.45831576')*df-D('.13453670352857916')*8*dt)
print('2,048-bin half-span Hz',abs(2048*df),'start label difference Hz',D('1724972561')-f0)
