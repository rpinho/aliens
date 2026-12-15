from catalog import *
if __name__=='__main__':
 batch([('match',"""SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, ruwe, parallax, astrometric_params, astrometric_n_good_obs_al, astrometry_origin FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',301.564386,44.456886,2.0)) AND phot_g_mean_mag BETWEEN 11.275 AND 12.276 AND bp_rp BETWEEN 0.485 AND 1.085""")]+[(n,'SELECT * FROM gaiadr4.'+n+' WHERE source_id IN (2081900940499099136,2081900944807842560)') for n in ['nss_acceleration_astro','nss_multiplicity','nss_vim_fl']])
