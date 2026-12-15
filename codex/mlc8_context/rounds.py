from compare import *
p=np.load(sys.argv[1] if len(sys.argv)>1 else 'round.npz',allow_pickle=False)
a=p['a']
assert a.shape==(12,35,16,8192) and np.isfinite(a).all() and a.min()>0
assert np.array_equal(a[:,0],np.load('spectra.npy',allow_pickle=False)[:,0])
assert np.max(abs(1926269531.25+df*p['channel']-1725000000-1000*p['offset']))<abs(df)/2
m=[]
print('offset_kHz early ON OFF max_scan_score scan anchor rate')
for j,o in enumerate(p['offset']):
    z=norm(a[:,j].astype(float))
    v=aperture(z,d);s,k,r=peaks(z);i=int(s.argmax())
    static=[score(v[idx].sum(axis=0))for idx in (slice(0,6),slice(6,12,2),slice(7,12,2))]
    out=[round(float(x[0]),4) for x in static]+[round(float(s[i]),4)]
    print(o,*out,27+i,int(k[i]),float(r[i]))
    m.append(out)
    if o==-30:
        assert p['channel'][j]+k[i]==70992297+51 and i==3 and s[i]>150
    if o==0:
        assert out[:3]==[.0063,.7465,.8499] and s[i]<5.1
m=np.array(m)
for name,w in [('100-kHz',slice(1,17)),('10-kHz',slice(17,35))]:
    print(name,'at least as strong',np.sum(m[w]>=m[0],axis=0).tolist(),'of',len(m[w]))
