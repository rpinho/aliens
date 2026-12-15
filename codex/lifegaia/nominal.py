from catalog import *
if __name__=='__main__':
 batch([('field'+str(i),f"""SELECT jd_time,bjd_fov{i} AS bjd,ra_fov{i} AS ra,dec_fov{i} AS dec,scan_angle_fov{i} AS theta,parallax_factor_al_fov{i} AS pf FROM gaiadr4.commanded_scan_law WHERE ra_fov{i} BETWEEN 300.36 AND 302.77 AND dec_fov{i} BETWEEN 43.65 AND 45.26""")for i in (1,2)])
