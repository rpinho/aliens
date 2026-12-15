from blind import *
assert Path('ircheck.txt').read_text().strip()=='True'
D.cut(folder,folder,True,True);D.measure(True,True)
rows=read('candidate.csv')
for q in rows:
 if q['detector']=='6':
  t=next(r for r in read('long_object.csv')if r['detector']=='6'and abs(float(q['mjd'])-float(r['mjd']))<1.e-5)
  assert all(abs(float(q[k])/float(t[k])-1)<1e-5 for k in ['wavelength','epsf','aperture'])
out=[]
for year in [2025,2026]:
 x,z=getcolors(rows,year)
 ref=next(q for q in read('ircheck.csv')if int(q['year'])==year)
 if D.ID not in x:print('too few pairs',year,len(z.get(D.ID,[])));continue
 ap,ep=np.exp(x[D.ID])/[float(ref['ap']),float(ref['epsf'])]
 out.append(dict(year=year,N=len(z[D.ID]),ap=ap,epsf=ep,passed=int(min(ap,ep)>1.5)))
if out:write('signal.csv',out)
