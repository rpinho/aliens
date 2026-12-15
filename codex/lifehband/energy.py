from prep import *
def run():
 rows=[]
 for row in read('variable.csv'):
  u,s,y,z=map(float,[row['T'],row['s'],row['smallest'],row['largest']])
  norm=c.value/(5000/u*1.e-6)
  cv=np.pi*2*h.value*norm**3/c.value**2/np.expm1(h.value*norm/(k_B.value*u))*1.e29
  m=np.array([y,z])/cv/(scale*s/A)*(u/4500)**4
  # Independent numerical frequency integral check
  nu=np.geomspace(1e10,1e16,50000)
  black=(nu/norm)**3*np.expm1(h.value*norm/(k_B.value*u))/np.expm1(np.minimum(700,h.value*nu/(k_B.value*u)))
  check=np.trapezoid(black,nu)*np.array([y,z])*1.e-29/(sigma_sb.value*4500**4*scale*s/A)
  assert np.all(abs(m-check)<1e-7)
  rows.append(dict(M=row['M'],T=u,cool_over_star_lo=m[0],cool_over_star_hi=m[1]))
 save('energy.csv',rows)
if __name__=='__main__':run()
