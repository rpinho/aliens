from catalog import *
ids='(2081900940499099136,2081900944807842560)'
if __name__=='__main__':
 batch([(n,'SELECT * FROM gaiadr4.'+n+' WHERE source_id IN '+ids) for n in ['all_source_astrometry','nss_two_body_orbit','bright_source_astrometry','nss_multiple_orbits','all_source_flags']])
