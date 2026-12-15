from more import *
def alt(k,src):
 q=src.split('QUERY=')[-1]
 from urllib.parse import unquote_plus
 q=unquote_plus(q)
 return 'https://gaia.aip.de/tap/sync?'+urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q})
if __name__=='__main__':
 for k,src in urls().items():
  if k in ['guid0','guid2','std2']:fetch(('aip'+k,alt(k,src)))
