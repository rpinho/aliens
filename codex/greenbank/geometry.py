from diagnostics import *
def coords(i):
 r,b=np.deg2rad([arc[i]['ra'],arc[i]['decl']])
 return np.array([np.cos(b)*np.cos(r),np.cos(b)*np.sin(r),np.sin(b)])
def sep(i,j):return np.rad2deg(np.arccos(np.clip(coords(i)@coords(j),-1,1)))
def run():
 v=list(csv.DictReader(open('velocities.csv')));rows=list(csv.DictReader(open('rows.csv')))
 print('separation',sep(0,6),'days',d[0]['mjd']-d[6]['mjd'])
 vec=[];y=[]
 for i in range(0,12,2):
  vel=np.array([[float(t[k]) for k in ['vx','vy','vz']] for t in v if int(t['scan'])==i])
  vec.append(vel.mean(axis=0)*F0/299792458.)
  y.append(np.mean([float(t['near_peak']) for t in rows if int(t['scan'])==i]))
 vec=np.array(vec);y=np.array(y)
 ans=[]
 for c in [0,3]:
  vec0=vec[c+2]-vec[c];obs=y[c+2]-y[c]
  ans.append(dict(case=arc[c*2]['candidate'],first=y[c],last=y[c+2],observed_shift=obs,model_at_target=vec0@coords(c*2),any_direction_max=np.linalg.norm(vec0),offsets_deg=[sep(c*2,j) for j in range(2*c+1,2*c+6,2)]))
 # For one fixed common carrier use three differences, permitting frequency unknown (absorbed in n)
 for sel in [[0,2,3,5],[0,1,2,3,4,5]]:
  V=vec[sel];a=y[sel]
  W=V-V.mean(axis=0);u=a-a.mean()
  n=np.linalg.lstsq(W,u,rcond=None)[0]
  s=np.linalg.svd(W,compute_uv=False)
  lb=s[-1]*max(abs(np.linalg.norm(n)-1)-.00020,0.)/np.sqrt(len(sel))
  print('cross-fit',sel,'norm',np.linalg.norm(n),'singular',s,'max lower bound Hz',lb)
  ans.append(dict(indices=sel,norm=np.linalg.norm(n),singular=s.tolist(),residual_lower_bound_Hz=lb))
 print(ans[:2])
 Path('geometry.json').write_text(json.dumps(ans,indent=2)+'\n')
if __name__=='__main__':run()
