from epochs import *
paths={}
for k,label in [('allsky',4),('3bandcryo',3)]:
 scans=sorted(set(r['obs_id'].split('_')[1]for r in csv.DictReader(open('archive/visits.csv'))if r['obs_collection']=='wise_'+k))
 tasks[k+'_meta']=f"SELECT scan_id,frame_num,band,scangrp,mjd_obs,qual_frame,saa_sep,moon_sep,qual_scan,magzp FROM allsky_{label}band_p1bm_frm WHERE scan_id in ('"+"','".join(scans)+"') AND band in (1,3) AND crval1 BETWEEN 77.5 AND 79.5 AND crval2 BETWEEN -26 AND -24"
 paths[k]=save(k+'_meta')
Path('meta.json').write_text(json.dumps(paths,indent=1))
