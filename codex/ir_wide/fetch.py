import subprocess
for t in ['allsky_4band_p3as_psd','allsky_4band_p1bs_psd']:
 path=t+'.csv'
 fields='ra,dec,w1mpro,w2mpro,w3mpro,w4mpro,w1sigmpro,w2sigmpro,w3sigmpro,w4sigmpro,cc_flags,nb,ph_qual,'+('ext_flg,designation' if 'p3' in t else 'mjd,qual_frame')
 query=f"SELECT {fields} FROM {t} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',43.5481993,5.8828558,0.000555555556))=1"
 subprocess.run(['curl','-sSL','--max-time','45','-G','https://irsa.ipac.caltech.edu/TAP/sync','--data-urlencode','REQUEST=doQuery','--data-urlencode','LANG=ADQL','--data-urlencode','FORMAT=csv','--data-urlencode','QUERY='+query,'-o',path],check=True)
