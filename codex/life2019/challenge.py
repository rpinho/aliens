from fitlib import *
rows=read('event.csv')
t,d,e,h=np.array([[float(r[k])for k in ['t','delta','sigma','base_err']]for r in rows]).T
g=[r['group']for r in rows]
groups=sorted(set(g))
obs=[q.split('_')[0]for q in g];night=[(o,r['night'])for o,r in zip(obs,rows)]
def eq(k):return np.array([[a==b for a in k] for b in k],int)
m=-2.5*np.log10(1-.011*np.clip((.4375-abs(t-T))/.18,0,1))
for rule in ['UTC','noon','one_obs']:
 key=night if rule=='UTC' else list(zip(obs,np.floor(t))) if rule=='noon'else obs
 C=np.diag(e**2)+eq(key)*.004**2+eq(g)*h[:,None]*h[None,:]
 w=np.linalg.solve(C,m);n=np.sqrt(m@w)
 print(rule,'equiv.nights',len(set(key)), 'score',round(d@w/n,4),'expect',round(n,4),'scale',round(d@w/n**2,4))
 # Use whitened projection as independent calculation
 L=np.linalg.cholesky(C)
 q=np.linalg.solve(L,m)
 assert abs((q@np.linalg.solve(L,d))-d@w)<1e-7
 rng=np.random.default_rng(2607)
 sim=L@rng.normal(size=(len(d),8192))
 aug=(sim+m[:,None]).T@w/n
 print('fresh injections and shams',sum(aug>=2.32635),sum(sim.T@w/n>=2.32635),sum((sim-m[:,None]).T@w/n>=2.32635))
for name in groups:
 i=np.array(g)==name
 print(name,int(sum(i)), 'median mmag vs expected',round(1000*np.median(d[i]),2),round(1000*np.median(m[i]),2),'hours',round((t[i].min()-T)*24,2),round((t[i].max()-T)*24,2))
