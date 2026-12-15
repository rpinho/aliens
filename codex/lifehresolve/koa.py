from search import *
urls['koa']='https://koa.ipac.caltech.edu/TAP/sync'
q={}
for inst in ('nirc2','nirc','osiris','nirspec'):
 q[inst]=tap('koa',f"select top 50 koaid,ra,dec from koa_{inst} where ra between 43.518 and 43.578 and dec between 5.852 and 5.913")
q['orionkoa']=tap('koa',"select top 3 koaid,ra,dec from koa_nirc2 where ra between 83.6 and 84 and dec between -5.6 and -5.2")
urls['viz']='https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync'
for k,table in [('las','II/319/las9'),('vhs','II/367/vhs_dr5')]:
 q[k]=tap('viz',f'''select top 3 * from "{table}" where 1=contains(point('ICRS',RAJ2000,DEJ2000),circle('ICRS',43.548273,5.882712,0.01))''')
if __name__=='__main__':fetch(q)
