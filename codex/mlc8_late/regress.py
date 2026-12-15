from core import *
def verify():
    rng=np.random.default_rng(4133)
    assert len(np.unique(PERM,axis=0))==720
    assert np.all(np.sort(PERM,axis=1)==np.arange(6))
    assert len(np.unique(SIGNS,axis=0))==64
    for fc in tracks():
        c=fc[0]
        # Distinct centers for each one of the 6 epochs keep each 3-bin sum independent for white noise.
        assert np.min(abs(np.diff(c,axis=0)))>2
        n=2048
        null=rng.normal(0,np.sqrt(48),size=(n,6,6))
        signal=np.eye(6)[None,:,:]*16*2.5
        faulty=rng.permuted(null+signal,axis=2)
        high_gain=np.ones(6);high_gain[2]=100
        stationary=np.repeat(rng.normal(size=(n,1,6)),6,axis=1)
        def counts(table):
            totals=sum(table[:,i,PERM[:,i]] for i in range(6))
            ge=np.sum(totals>=totals[:,0:1]-1e-8,axis=1)
            return int((ge<=3).sum())
        checks=[counts(v)for v in (null+signal,null,faulty,stationary,(null+signal)*high_gain[None,:,None])]
        print('2048 exact scan permutations planted, noise, reshuffled labels, stationary, gain x100',checks)
        assert checks[0]>=2020 and max(checks[1:3])<32 and checks[3]==0
        # Row-permutation and epoch permutations computed using a distinct implementation.
        z=rng.normal(size=(6,16,1024));ix=np.arange(16)
        z[np.arange(6)[:,None],ix,512+c]+=2.5
        q=np.lib.stride_tricks.sliding_window_view(z,3,axis=-1).sum(axis=-1)
        col=c+511
        w=sum(q[i,ix[None,:],col[PERM[:,i]]].sum(axis=1) for i in range(6))
        ge=int((w>=w[0]-1e-8).sum())
        pr=np.random.default_rng(908).random((4096,6,16)).argsort(axis=-1)
        r=sum(q[i,ix[None,:],col[i,pr[:,i]]].sum(axis=1)for i in range(6))
        re=int((r>=w[0]-1e-8).sum())
        assert shuffles(z,c)==(re,ge)
        # A time-independent spectrum cannot establish a time-ordered track.
        stationary=np.broadcast_to(z[:,0:1],z.shape)
        assert shuffles(stationary,c)[0]==4096
        assert shuffles(np.broadcast_to(z[0:1],z.shape),c)[1]==720
if __name__=='__main__':verify()
