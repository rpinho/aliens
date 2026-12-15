"""Post-result alternate screen model for the passing method only, no CK target."""
from pair import *
def run():
    assert json.loads(Path('decision.json').read_text())==['aperture']
    data=inputs(True)[ID]
    t=library('aperture')[1]
    loss=[]
    for q in data:
        blue=q[:,0];red=q[:,1]
        pred=np.log(bb(red[None,:],t[:,None])/bb(blue[None,:],t[:,None]))
        law_color=np.array([np.interp(blue,W,v)-np.interp(red,W,v)for v in SCREEN])
        # Evaluate blackbodies analytically without wavelength interpolation.
        ds=pred[:,None,None,:]+law_color[None,:,None,:]*E[None,None,:,None]
        r=np.median(np.log(q[:,3])[None,None,None,:]-ds,axis=3)
        loss.append(abs(r))
    loss=np.stack(loss,axis=-1)
    const=np.exp(np.min(np.max(loss,axis=3)))
    np.testing.assert_allclose(const,float(read('target.csv')[0]['factor']),rtol=1e-5)
    rows=[]
    for cap in [.35,.70,1.,1.5,2.,2.5,3.]:
        selected=loss[:,:,E<=cap+1e-6,:]
        fixed=selected.max(axis=3).min(axis=2)
        changing=selected.min(axis=2).max(axis=2)
        rows.append([cap,np.exp(fixed.min()),np.exp(changing.min()),np.sum(fixed<=np.log(1.25)),np.sum(changing<=np.log(1.25))])
    write('varying.csv','max_ebv fixed_factor variable_factor fixed_shapes variable_shapes',rows)
    times=[];coverage=[]
    for season in [1,2,3]:
        a=[v[v[:,6]==season,7] for v in data]
        gap=min(max(x,y,z)-min(x,y,z)for x in a[0]for y in a[1]for z in a[2])
        times.append([season,min(map(min,a)),max(map(max,a)),gap])
    write('timing.csv','season first_mjd last_mjd shortest_three_pair_span_days',times)
if __name__=='__main__':run()
