from more import *
def run():
 a=[u.split('QUERY=')[-1]for k,u in urls().items() if k in ('guid0','guid2','std2')]
 from urllib.parse import unquote_plus
 q=[unquote_plus(z) for z in a]
 expr=' OR '.join('('+s.split(' WHERE ')[-1]+')' for s in q)
 s=q[0].split(' WHERE ')[0]+' WHERE '+expr
 fetch(('gaia3','https://gea.esac.esa.int/tap-server/tap/sync?'+urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':s})))
if __name__=='__main__':run()
