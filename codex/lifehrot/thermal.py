from design import *
from astropy.constants import G,M_sun,L_sun,sigma_sb,au
def case(P,L,M):
 GM=G.value*M_sun.value*M
 r=np.cbrt((P*86400/(2*np.pi))**2*GM)
 Teq=(L*L_sun.value/(16*np.pi*sigma_sb.value*r*r))**.25
 Tday=2**.5*Teq
 r1150=(L*L_sun.value/(16*np.pi*sigma_sb.value*1150**4))**.5
 p1150=2*np.pi*np.sqrt(r1150**3/GM)/86400
 return r/au.value,Teq,Tday,r1150/au.value,p1150,(1150/Teq)**4
def main():
 rng=np.random.default_rng(82)
 l=rng.uniform(.1,1,8192);m=rng.uniform(.4,1,8192);p=rng.uniform(1,100,8192)
 r,t,day,r0,p0,q=case(p,l,m)
 assert np.max(abs((p0/p)**(1/3)*1150-t))<1.e-9
 assert np.max(abs(r*r/(r0*r0)-q))<1.e-9
 assert np.allclose(q,(1150/day)**4*4)
 assert np.allclose(case(p0,l,m)[1],1150)
 j=rng.permutation(len(p0));match=abs(case(p0[j],l,m)[1]-1150)<1.e-7
 assert np.array_equal(match,j==np.arange(len(j)))
 rows=[]
 meta=read('dr4_ap_xp')[0]
 for label,L,M in [('static',float(read('physical')[0]['L']),float(meta['mass_gspphot'])),('flame',float(meta['lum_flame']),float(meta['mass_flame'])),('hot',.35,.6),('cool',.17,1.)]:
  r,t,d,a,p,q=case(P,L,M)
  rows.append(dict(name=label,M=M,L=L,orbit_au=r,grain_K=t,patch_K=d,r1150_au=a,P1150_d=p,ratio=q))
 save('thermal',rows)
if __name__=='__main__':main()
