from common import *
f=np.load('tpf.npz')
t=f['t'];Y=f['Y'].astype(float);ap=f['ap'];shift=f['shift']
def analyze():
 d=np.linalg.norm((pos-pos[0])*scale,axis=1)
 xy=f['xy']
 rows=[dict(id=ids[i],separation=d[i],bp_rp=color[i],G=mag[i],Gfraction=10**(-.4*(mag[i]-mag[0])),x=xy[i,0],y=xy[i,1])for i in d.argsort() if d[i]<80]
 write('neighbors.csv',rows)
 print('Predicted target position',np.round(xy[0],3),'nearest',np.round(xy[d.argsort()[1]],3))
 print('Relative G flux within r',[(r,round(np.sum([q['Gfraction']for q in rows[1:] if q['separation']<r]),6))for r in (4,6,10,20,40)])
 py,px=np.mgrid[0:11,0:11]
 def center(img,mask):
  w=img*mask
  return np.array([(x*w).sum(axis=(-1,-2))/w.sum(axis=(-1,-2)) for x in (px,py)])
 rows=[];data={}
 for base in (1.6,1.0):
  for variable in (False,True):
   sel=np.isfinite(shift).all(1)&np.isfinite(Y).all((1,2))
   outside=sel&(abs(t)>.60)&(abs(t)<base);inside=sel&(abs(t)<.22)
   x=np.stack([np.ones(len(t)),t],axis=1)
   if variable:x=np.column_stack([x,shift-np.nanmedian(shift,axis=0)])
   p=np.linalg.lstsq(x[outside],Y[outside].reshape(outside.sum(),-1),rcond=None)[0]
   pred=(x[inside]@p).reshape((inside.sum(),11,11));model=pred.mean(0)
   diff=np.mean(pred-Y[inside],axis=0)
   name=f"{base}_{int(variable)}";data[name]=diff
   for tag,mask in [('SAP',ap),('core',np.hypot(px-xy[0,0],py-xy[0,1])<1.7),('outer',np.hypot(px-xy[0,0],py-xy[0,1])<2.5)]:
    pos0=center(model,mask);diff0=center(diff,mask)
    delta=center(Y[inside].mean(0),mask)-pos0
    r=dict(baseline=base,pointing=int(variable),mask=tag,depth=diff[mask].sum()/model[mask].sum(),baseline_x=pos0[0],baseline_y=pos0[1],diff_x=diff0[0],diff_y=diff0[1],offset=np.linalg.norm(diff0-pos0),delta_x=delta[0],delta_y=delta[1],outside_count=outside.sum(),inside_count=inside.sum())
    rows.append(r)
    if tag=='SAP':print('SAP',name,'depth',round(r['depth'],5),'centroids baseline,difference',np.round(pos0,3),np.round(diff0,3),'delta milli-px',np.round(delta*1000,3))
 write('centroids.csv',rows)
 np.savez_compressed('images.npz',**data)
if __name__=='__main__':analyze()
