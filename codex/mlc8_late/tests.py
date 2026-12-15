from core import *
def tests():
    assert len(S)==3011 and len(PERM)==720 and len(SIGNS)==64
    e,o=tracks()
    print('rates and bins',e[1],o[1],e[2],o[2])
    assert np.min(abs(e[0]-o[0]))>2
    rng=np.random.default_rng(20261213)
    # Test all exact scan permutations and both forecast powers at reduced bandwidth.
    trials=2048
    n=np.zeros((4,4),int)
    ix=np.arange(16)[None,:];sc=np.arange(6)[:,None]
    for i in range(trials):
        c,w=(e[0],o[0]) if i%2 else (o[0],e[0])
        m=rng.normal(size=(6,16,1024)).astype('f4')
        d=np.r_[0,-np.arange(32,261,4),np.arange(32,261,4)]
        p=m.copy();p[sc,ix,c+512]+=2.5
        q=m.copy();q[sc,ix,rng.integers(10,1014,size=(6,16))]+=2.5
        for j,(a,k) in enumerate(((p,c),(q,c),(m,c),(p,w))):
            v=pools(a,k,d);s,g,votes=score(v)
            n[j,0]+=s>4
            n[j,1]+=g==0
            n[j,2]+=votes>=4
            n[j,3]+=s>4 and g==0 and votes>=4
        left=pools(p,c,np.array([0]))[:,0]; right=pools(p,w,np.array([0]))[:,0]
        l=dict(pass_gate=True,scans=left,clipped=left)
        r=dict(pass_gate=True,scans=right,clipped=right)
        assert compare(l,r)['wins'] and not compare(r,l)['wins']
    print('2048 each planted, scrambled, noise, random paired tracks at reduced bandwidth',n.tolist())
    assert n[0,-1]>2020 and np.max(n[1:,-1])<20
    # Matched full dimensions and exact scan and row tests.
    a=rng.standard_normal((6,16,16384))
    for c,_,_ in [e,o]:
        v=a.copy();v[sc,ix,c+8192]+=2.5
        got=assess(v,c)
        print('full-size injection',got['row_ge'],got['scan_ge'],got['pass_gate'])
        assert got['pass_gate']
        b=assess(v,e[0] if c is o[0] else o[0])
        assert not b['pass_gate'] and compare(got,b)['wins']
    assert passing((5,0,4),5,20,3)
    assert not passing((5,0,4),5,21,3)
    assert not passing((5,0,4),5,20,4)
    assert not passing((5,1,4),5,20,3)
    assert not passing((4,0,4),5,20,3)
    assert not passing((5,0,3),5,20,3)
    assert not passing((5,0,4),4,20,3)
if __name__=='__main__':tests()
