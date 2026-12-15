from more import *
from urllib.parse import unquote_plus
def run():
 for k,u in urls().items():
  if k not in ['guid0','guid2','std2']:continue
  ra,dec=unquote_plus(u.split('QUERY=')[-1]).split("CIRCLE('ICRS',")[1].split(',')[:2]
  fetch(('cone'+k,'https://vizier.cds.unistra.fr/viz-bin/asu-tsv?'+urlencode({'-source':'I/355/gaiadr3','-c':ra+' '+dec,'-c.rs':'28.8','-out':'Source,RA_ICRS,DE_ICRS,pmRA,pmDE,Plx,Gmag,RUWE','Gmag':'<15'})))
if __name__=='__main__':run()
