from more import *
def asq(k,src):
 from urllib.parse import unquote_plus
 q=unquote_plus(src.split('QUERY=')[-1])
 q=q.replace("source_id,ra,dec,ref_epoch,pmra,pmdec,parallax,phot_g_mean_mag,ruwe",'Source,RA_ICRS,DE_ICRS,pmRA,pmDE,Plx,Gmag,RUWE').replace("gaiadr3.gaia_source",'"I/355/gaiadr3"').replace('phot_g_mean_mag','Gmag').replace('ra,dec','RA_ICRS,DE_ICRS')
 return 'https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync?'+urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q})
if __name__=='__main__':
 for k,src in urls().items():
  if k in ['guid0','guid2','std2']:fetch(('viz'+k,asq(k,src)))
