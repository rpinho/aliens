"""Idealized two-bin color leverage only, no target measurements."""
from gates import *
r=read('control_summary.csv')
raw=np.array([float(v['ratio']) for v in r if v['mode']=='epsf'])
raw=raw[np.isfinite(raw)]
rng=np.random.default_rng(1837)
draw=rng.choice(raw,size=10000)
def bb(temp):
    # B_nu at 4.545 and 4.87 um in proportional units
    lam=np.array([4.545,4.87])
    f=lam**(-3)/np.expm1(14387.76877/lam/temp)
    return f[1]/f[0]
out=[]
for t in [4000,4500,5000]:
    for d in [350,450,600,800,1000,1200,1800]:
        for f in [.25,.50,.75,1.]:
            s=1+f*(bb(d)/bb(t)-1)
            out.append([t,d,f,s,np.mean(draw*s>1.18)])
write('illustrative_power.csv','star_K red_K blue_bin_red_fraction ratio recovery',out)
