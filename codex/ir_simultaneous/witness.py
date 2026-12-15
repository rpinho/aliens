from history import *
def mags(scale,eb,temp,curve):
    # Vector of dates, amplitude in mJy per unit Planck shape.
    out=[]
    for band in ['g','r']:
        p=Table.read('pass/'+band+'.xml',format='votable')
        w=np.asarray(p['Wavelength'])*1e-4
        response=np.asarray(p['Transmission'])/w
        d=np.diff(w);wt=.5*(np.r_[0,d]+np.r_[d,0])*response
        k=ext(w)[curve]
        flux=(np.exp(-eb[:,None]*k[None,:])@(wt*bb(w,temp)))/wt.sum()
        out.append(magnitudes(np.exp(scale)*flux))
    return np.array(out).T
def optical_bounds(y,k,temp,curve,maxE):
    d=k[:,0]-k[:,1]
    e0=(y[:,1]-y[:,0])/d
    left=np.maximum(e0-2*tol/d,0.);right=np.minimum(e0+2*tol/d,maxE)
    assert np.min(right-left)>-1e-8
    # Every optical opacity exceeds the infrared ones. The brightest feasible
    # optical flux thus occurs at the minimum viable E and maximum viable scale.
    bright=(y+k*left[:,None]+tol).min(axis=1)
    faint=(y+k*right[:,None]-tol).max(axis=1)
    return mags(bright,left,temp,curve),mags(faint,right,temp,curve)
def witness(y,k,maxE):
    lo,hi,center=intervals(y,k,maxE)
    if lo.max()<=hi.min():s=np.full(len(y),.5*(lo.max()+hi.min()))
    else:s=np.clip(np.clip(center,hi.min(),lo.max()),lo,hi)
    e_lo=np.maximum(((s[:,None]-y-tol)/k).max(axis=1),0.)
    e_hi=np.minimum(((s[:,None]-y+tol)/k).min(axis=1),maxE)
    assert np.all(e_lo<=e_hi+1e-8)
    eb=.5*(e_hi+e_lo)
    return s,eb
def run():
    assert json.loads(Path('witness_gate.json').read_text())['open']
    z,index,w,f,S,K,y=parseobs(inputs(True)[ID])
    assert w.min()>=.745
    for band in ['g','r']:
        p=Table.read('pass/'+band+'.xml',format='votable')
        wl=np.asarray(p['Wavelength'])*1e-4
        assert np.all(ext(wl[np.asarray(p['Transmission'])>0]).min(axis=1)>K[0].max(axis=(1,2)))
    summary=[];details=[]
    for cap in [.35,.7,1.,2.,3.]:
        span=solve(y,K,cap)
        candidates=np.argwhere(np.isfinite(span))
        summary.append([cap,len(candidates)])
        if len(candidates)==0 or cap!=3.:continue
        t,r=np.unravel_index(span.argmin(),span.shape)
        s,e=witness(y[t,0],K[0,r],cap)
        lp=check_lp(y[t,0],K[0,r],cap,tol)
        np.testing.assert_allclose(lp,np.ptp(s),atol=1e-7)
        expected=np.exp(S[t,0]+s[:,None]-e[:,None]*K[0,r])
        ratio=np.maximum(expected/f,f/expected)
        assert ratio.max()<=1.25+1e-8
        pred=mags(s,e,temps[t],r)
        bounds=[optical_bounds(y[t0,0],K[0,r0],temps[t0],r0,cap)for t0,r0 in candidates]
        bright=np.min([v[0]for v in bounds],axis=0)
        faint=np.max([v[1]for v in bounds],axis=0)
        assert np.all(bright<=pred+1e-8)and np.all(pred<=faint+1e-8)
        for j,row in enumerate(z):
            details.append([row[7],index[j],*w[j],*f[j],*expected[j],*ratio[j],e[j],s[j],*pred[j],*bright[j],*faint[j]])
        # A parameter choice that proves feasibility, explicitly not an inferred temperature.
        meta={'shape_index':int(t),'Rv_index':int(r),'n':len(z),'worst_factor':float(ratio.max()),'min_ebv':float(e.min()),'max_ebv':float(e.max()),'scale_factor':float(np.exp(np.ptp(s)))}
        Path('witness.json').write_text(json.dumps(meta,indent=2)+'\n')
    write('feasible.csv','max_E shapes',summary)
    write('history.csv','mjd pair short_um long_um short_mJy long_mJy predicted_short predicted_long factor_short factor_long E log_scale predicted_g predicted_r bright_g bright_r faint_g faint_r',details)
    print('number of certified time points',len(details))
if __name__=='__main__':run()
