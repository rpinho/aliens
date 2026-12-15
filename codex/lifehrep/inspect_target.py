from blind import *
def main():
 assert Path('revised.txt').read_text().strip()=='True'
 D.cut(folder,folder,True,True);D.measure(True,True)
 rows=read('candidate.csv')
 old=read('long_object.csv')
 for r in rows:
  if int(r['frame'])in (1,3):continue
  q=next(z for z in old if z['detector']==r['detector']and abs(float(z['mjd'])-float(r['mjd']))<1.e-5)
  for k in ['wavelength','epsf','aperture']:assert abs(float(r[k])/float(q[k])-1)<1.e-5
 out=[]
 for i in [1,2,3]:
  for m in ['aperture','epsf']:
   q=colors(rows,i,m)
   center=float(next(r for r in read('control.csv')if int(r['frame'])==i+1 and r['method']==m)['center'])
   far=next((r for r in read('validation_gate.csv')if int(r['frame'])==i+1),None)
   if D.ID in q:
    out.append(dict(frame=i+1,method=m,local=q[D.ID]/center,outer=q[D.ID]/float(far['ap' if m=='aperture'else 'epsf'])if far else None))
 if out:write('contrast.csv',out)
if __name__=='__main__':main()
