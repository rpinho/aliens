from pathlib import Path
import requests,concurrent.futures,hashlib
geo="1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',43.5482728614,5.882712239,0.00833333))"
irsa='https://irsa.ipac.caltech.edu/TAP/sync'
gaia='https://gea.esac.esa.int/tap-server/tap/sync'
simbad='https://simbad.cfa.harvard.edu/simbad/sim-tap/sync'
queries={t:(irsa,f'select * from {t} where '+geo) for t in ['fp_psc','allwise_p3as_psd','catwise_2020']}
queries.update({'dr3':(gaia,'select * from gaiadr3.gaia_source where '+geo),'class':(gaia,'select * from gaiadr3.astrophysical_parameters where source_id=5628404318169472'),'simbad':(simbad,'select basic.*,ids.ids from basic join ids on basic.oid=ids.oidref where '+geo)})
queries.update({t:(gaia,"select * from gaiadr3."+t+" where source_id=5628404318169472") for t in ["vari_classifier_result","vari_summary","vari_rotation_modulation"]})
queries["dr4"]=(gaia,"select * from gaiadr4.gaia_source where "+geo)
queries["dr4_tables"]=(gaia,"select table_name,description from tap_schema.tables where schema_name='gaiadr4'")
queries["dr4var"]=(gaia,"select * from gaiadr4.vari_classifier_result where source_id=5628404318169472")
queries.update({"dr4_"+t:(gaia,"select * from gaiadr4."+t+" where source_id=5628404318169472") for t in ["vari_rotation_modulation","vari_yso","nss_multiplicity","vari_rad_vel_statistics","ap_emission","ap_xp","ap_class_ir","ap_rvs"]})
def get(t):
    base,q=queries[t]
    out=Path('catalogs')/f"{t}.csv"
    if out.exists(): return
    try:
        r=requests.get(base,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},timeout=60)
        print(t,r.status_code,len(r.content),r.text[:120])
        if r.ok and '<' not in r.text[:10] and ',' in r.text[:200]: 
            out.write_bytes(r.content)
            out.with_suffix('.url').write_text(r.url+'\n')
    except Exception as ex: print(ex)
Path('catalogs').mkdir(exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(get,queries))
