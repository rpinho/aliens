from map import *
q0=queries()['mast']
def run():
 query(('mast2',(q0[0],dict(q0[1],query="SELECT TOP 100 obs_collection,obs_id,t_min,t_max FROM ivoa.obscore WHERE t_min<61072 AND t_max>61068 AND 1=INTERSECTS(CIRCLE('ICRS',43.54838,5.88244,0.01),s_region)"))))
if __name__=='__main__':run()
if __name__=='__main__':
 url='https://eas.esac.esa.int/tap-server/tap/sync'
 centre=" AND s_ra BETWEEN 43 AND 44 AND s_dec BETWEEN 5 AND 6.5"
 opts=[('mast3',(q0[0],dict(q0[1],query=q0[1]['query']+centre))),('eso',('https://archive.eso.org/tap_obs/sync',q0[1])),('euclid',(url,q0[1]))]
 with ThreadPoolExecutor(3)as pool:list(pool.map(query,opts))
