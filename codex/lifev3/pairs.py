from models import *
def paired(name,r):
 x,d,m,e=windows(name,r);base=abs(x)>1.7;ev=abs(x)<.4375+spec[name][1]
 dates=np.unique(d[base])
 vals=[]
 for i in range(len(m)):
  z=[]
  for j in range(1,len(m)):
   if i==j:continue
   a=m[i]-m[j]
   if not np.isfinite(a[ev]).all():continue
   q=np.array([med(a[d==date]) for date in dates])
   if np.isfinite(q).sum()<3:continue
   z.append(np.median(a[ev])-med(q))
  vals.append(np.median(z) if len(z)>=4 else np.nan)
 return np.array(vals)
def challenge():
 out=[];data={}
 for cat in spec:
  for w in ([40,80]if cat=='TESS'else [20]):
   a=paired(cat,w);data[cat]=a
   out.append(dict(cat=cat,width=w,n=np.isfinite(a).sum(),delta=a[0],rank=sum(a>=a[0]),mad=1.4826*med(abs(a[1:]-med(a[1:])))))
 a=data['Gminus'];b=data['Gplus']
 rows=[]
 for label,v in [('average',(a+b)/2),('minimum',np.minimum(a,b)),('difference',(a-b)/2)]:
  rows.append(dict(metric=label,n=np.isfinite(v).sum(),depth=v[0],rank=sum(v>=v[0]),n_negative=sum(v<0)))
 write('joint.csv',rows);write('pair.csv',out)
 valid=np.isfinite(a)&np.isfinite(b);valid[0]=False
 n=8192;u=np.random.default_rng(90102)
 series=[]
 for group in ['linked','scrambled','reversed']:
  x=u.choice(np.where(valid)[0],n);y=x if group!='scrambled'else u.choice(np.where(valid)[0],n)
  t=np.minimum(a[x],b[y]*(1 if group!='reversed'else -1))
  depth=-2.5*np.log10(1-.011)
  series.append(dict(kind=group,stars=sum(valid),false_rate=np.mean(t>depth/2),power=np.mean(t+depth>depth/2),n_shallow=int(np.sum(t+depth<min(a[0],b[0])))))
 write('scramble.csv',series)
 x,d,m,e=windows('W2',20);v=x[abs(x)<.4515]
 lco=read('blocks16.csv');interp=[]
 for band in ['gp','rp','ip']:
  rows=[q for q in lco if q['ap']=='7' and q['method']=='median' and q['band']==band]
  t=np.array([float(q['time'])for q in rows])
  assert np.all(t[0]<v)and np.all(t[1]>v)
  def at(key):return np.median(np.interp(v,t,[float(q[key])for q in rows]))*2.5/np.log(10)
  interp.append(dict(band=band,asassn_delta=data['W2'][0],lco_interp=at('fade'),lco_exp=at('expected'),left_minutes=(v[1]-t[0])*1440,right_minutes=(t[1]-v[1])*1440))
 write('maui.csv',interp)
if __name__=='__main__':challenge()
