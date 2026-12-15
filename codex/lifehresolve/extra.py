from search import *
s=point.replace('s_region','fov')
orion=point.replace('43.548273,5.882712','83.818,-5.392')
q={label:tap('esa',f'SELECT COUNT(*) AS n FROM {table} WHERE '+s)for label,table in [('nisp','observations.mv_euclid_mosaic_product_nisp'),('hst','observations.mv_v_v_hst_mmi_observation_infrared_fdw_fdw')]}
for name in ('cadc','eso','euclid'):q[name+'_orion']=tap(name,g+orion)
q['mastcontrol']=tap('mast',g+bounds.replace('43.3 AND 43.8','83.55 AND 84.05').replace('5.63 AND 6.14','-5.65 AND -5.14')+" AND obs_collection IN ('HST','JWST','HLA')")
q['twomass']=('https://irsa.ipac.caltech.edu/SIA',dict(COLLECTION='twomass_allsky',POS='circle 43.548273 5.882712 0.0008',RESPONSEFORMAT='CSV'))
q['eso_near']=tap('eso',g+bounds)
q['euclid_alt']=tap('euclid','SELECT COUNT(*) as count_tables FROM TAP_SCHEMA.tables')
q['ukidss']=('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',{'-source':'II/319/las9','-c':'43.548273 +5.882712','-c.rs':'120','-out.max':'20'})
q['vista']=('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',{'-source':'II/367/vhs_dr5','-c':'43.548273 +5.882712','-c.rs':'120','-out.max':'20'})
if __name__=='__main__':fetch(q)
