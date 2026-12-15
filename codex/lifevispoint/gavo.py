from more import *
from urllib.parse import unquote_plus
if __name__=='__main__':
 allq=[unquote_plus(u.split('QUERY=')[-1])for k,u in urls().items()if k.startswith(('std','guid'))]
 q=allq[0].split(' WHERE ')[0]+' WHERE '+' OR '.join('('+v.split(' WHERE ')[1]+')'for v in allq)
 q=q.replace('gaiadr3.gaia_source','gaia.dr3lite').replace(',ref_epoch','').replace(',ruwe','')
 fetch(('gavo','https://dc.g-vo.org/tap/sync?'+urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q})))
