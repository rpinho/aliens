from measure import *
def unit(i):
 a,b=np.radians([15*h[i]['ra'],h[i]['decl']])
 return np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)])
def separation(i,j):return np.degrees(np.arccos(np.clip(unit(i)@unit(j),-1,1)))
def physical():
 vel=list(csv.DictReader(open('velocities.csv')))
 obs={};pv={};ans=[]
 for i in (38,40,42):
  pv[i]=np.array([[float(r[k]) for k in ['vx','vy','vz']] for r in vel if int(r['scan'])==i])*F0/299792458.
  s,f,r=search(i)
  obs[i]=f
  for j in (38,40):
   if j>=i:continue
   delta=pv[i].mean(axis=0)-pv[j].mean(axis=0)
   change=obs[i]-obs[j]
   ans.append(dict(first=j,second=i,seconds=ts[i]-ts[j],delta_hz=change,expected_hz=delta@unit(38),max_hz=np.linalg.norm(delta),discrepancy_hz=change-delta@unit(38)))
 dump('doppler',ans)
 return ans
if __name__=='__main__':
 print(physical());print([separation(38,i) for i in (39,41,43,36,37,44,45,100)])
