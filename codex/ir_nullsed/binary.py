from common import *
def parse(value):
    try:return float(value.rstrip(':'))
    except ValueError:return np.nan
def sequence():
    seq=[]
    for line in Path('raw/dwarfs.txt').read_text().splitlines():
        if not line or line[0]not in 'FGKMLT' or len(line.split())<28:continue
        a=line.split()
        if not a[0].endswith('V') or not np.isfinite(parse(a[1])):continue
        ks,w1,w2=map(parse,a[22:25])
        if np.isfinite(ks):seq.append([ks,w1,w2])
    z=np.array(sorted(seq))
    good=np.isfinite(z).all(axis=1)
    z=z[(z[:,0]>=min(z[good,0]))&(z[:,0]<=max(z[good,0]))]
    for j in [1,2]:
        a=np.isfinite(z[:,j])
        z[~a,j]=np.interp(z[~a,0],z[a,0],z[a,j])
    return z
def colors():
    z=sequence()
    f=10**(-.4*np.stack([z[:,0],z[:,0]-z[:,1]-z[:,2]],axis=1))
    a,b=np.triu_indices(len(z))
    paired=f[a]+f[b]
    m=-2.5*np.log10(np.concatenate([f,paired]))
    ext=factors([2.159,4.60]).reshape(-1,2)
    total=m[:,None,:]+ext
    print('dwarf sequence',len(z),'pairs',len(paired),'total grid',total.shape[:2])
    return total[:,:,0],total[:,:,0]-total[:,:,1]
def evaluate(hold):
    if hold and not permitted('binary'):raise RuntimeError('closed')
    mag,col=colors();result=[]
    for k in observations(hold):
        b=match(k,'twomass');w=match(k,'allwise')
        if b is None or w is None:continue
        M=float(b['k_m'])+5*np.log10(float(G[k]['parallax']))-10
        ck=float(b['k_m'])-float(w['w2mpro'])
        compatible=abs(mag-M)<=.60
        if compatible.sum()==0:continue
        upper=col[compatible].max()
        result.append([k,b['designation'],b['sep'],w['designation'],w['sep'],b['k_m'],w['w2mpro'],w['w2sigmpro'],w['cc_flags'],w['nb'],w['ext_flg'],M,ck,compatible.sum(),upper,ck-upper,int(ck-upper>.30)])
    tag='holdout' if hold else 'field'
    write(tag+'_binary.csv','source tmass sep2 wise sepw Ks W2 W2_error flags nb ext_flg M_Ks Ks_W2 compatible max_color residual positive',result)
    if hold and len(result)!=1:raise RuntimeError('binary test coverage insufficient')
    return np.array([r[-2]for r in result])
def verify():
    r=evaluate(False)
    n=len(r);rng=np.random.default_rng(13971);N=10000
    i=rng.integers(n,size=N);j=(i+rng.integers(1,n,size=N))%n
    ok=n>=30;stats=[]
    for name,u in [('observed',r),('direct',r[i]),('pairs',.5*(r[i]+r[j])),('scramble',np.median(r)+(r[i]-np.median(r))*rng.choice([-1.,1.],N)),('added',r[i]+1.25)]:
        f=np.mean(u>.30)
        ok &= f>=.90 if name=='added'else f<=.05 if name=='observed'else f<.05
        stats.append([name,n,len(u),f,np.median(u)])
    write('binary_gate.csv','case stars n positive median_margin',stats)
    Path('binary.json').write_text(json.dumps({'open':bool(ok)})+'\n')
    print('binary gate',ok)
if __name__=='__main__':
    if sys.argv[1]=='field':verify()
    if sys.argv[1]=='open':evaluate(True)
