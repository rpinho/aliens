"""Post-hoc calendar and cross-checks. Importing field runs the original checks."""
import math
import numpy as np
from field import (d,M,n,c,f,ce,fl,rows,ids,table,unit,bias,combine,pm,mag)
assert np.all(d==d[0])
assert len(set(ids))==128
for band in ['w1','w2']:
    assert len({r[band+'_id'] for r in rows})==17*n
assert all(r['color_control']=='1' for r in rows)
def metrics(flux,pos):
    F=M@flux;C=M@pos.reshape(n,17,4)
    co,_=bias(F,C)
    return F,C,np.max(np.abs(np.median(combine(co),axis=0)))
def calendar(F,C,obs,mode):
    # Same temporal permutation across the field preserves simultaneous artifacts.
    rng=np.random.default_rng(5009)
    orders=[]
    blocks=[np.where(d[0]==sign)[0] for sign in (1,-1)]
    if mode=='rotations':
        for x in range(len(blocks[0])):
            for y in range(len(blocks[1])):
                idx=np.arange(17)
                for seq,shift in zip(blocks,[x,y]):idx[seq]=np.roll(seq,shift)
                orders.append(idx)
        orders=orders[1:]
    else:
        for j in range(4999):
            idx=np.arange(17)
            for seq in blocks:idx[seq]=rng.permutation(seq)
            orders.append(idx)
    draws=[]
    for start in range(0,len(orders),50):
        idx=np.array(orders[start:start+50])
        reorder=np.take(F,idx,axis=1).transpose(1,0,2,3)
        ff=M[None]@reorder
        scores=[]
        for sign in (1,-1):
            mask=(d==sign)[...,None]
            scores.append((unit(ff*mask).swapaxes(-1,-2)@(C*mask))/np.sqrt(mask.sum(axis=1)[...,None]))
        v=combine(np.stack(scores,2))
        draws.extend(np.max(np.abs(np.median(v,axis=1)),axis=(1,2,3)))
    return [mode,len(draws),obs,(1+np.sum(draws>=obs))/(len(draws)+1),np.quantile(draws,.95)]
cal=[]
for label,flux,pos in [('raw',f,c),('corrected',fl,ce)]:
    F,C,obs=metrics(flux,pos)
    for mode in ('rotations','calendar_shuffle'):cal.append([label,*calendar(F,C,obs,mode)])
table('calendar','sample mode alternatives observed p q95',cal)
# Each source uses a completely disjoint bank of 64 references from the other half.
sel=np.random.default_rng(6011).permutation(n)<n//2
alt=f.copy();ac=c.copy()
for a in [sel,~sel]:
    alt[a]/=np.median((f/np.median(f,axis=1,keepdims=True))[~a],axis=0)
    ac[a]-=np.median((c-np.median(c,axis=1,keepdims=True))[~a],axis=0)
_,R,obs=metrics(alt,ac)
sig=np.sqrt((R.reshape(n,17,2,2)**2).sum(axis=(1,3))/26)
source_limit=[]
for rate in [.01,.001]:
    required=math.floor(math.log(.05)/math.log1p(-rate))+1
    assert 1-.05**(1/required)<rate<=1-.05**(1/(required-1))
    source_limit.append([rate,required,17*required,34*required])
table('required','upper zero_flag_sources paired_visits band_measurements',source_limit)
table('split','bank_size median_sd1 median_sd2 max_flux_shift',[[n//2,*np.median(sig,axis=0),obs]])
# Deterministic direction guard: equal signed RMS shifts must be even, then odd.
z=M@np.random.default_rng(7001).normal(size=(n,17,1))
for flip in [False,True]:
    scale=sum((unit(z*(d==s)[...,None])*np.sqrt((d==s).sum(axis=1)[:,None,None])) for s in [1,-1])
    shift=scale*(d[...,None] if flip else 1)
    estimate=combine(bias(z,shift)[0])
    assert np.max(np.abs(estimate[:,int(flip)]-1))<1e-10
    assert np.max(np.abs(estimate[:,1-int(flip)]))<1e-10
assert np.sum(pm>=80)==6
assert 35<np.median(sig[:,1])<50
