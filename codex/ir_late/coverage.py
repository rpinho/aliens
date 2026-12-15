from measure import *
from astropy.table import Table
from astropy.time import Time
from collections import Counter
from fetch import selected
from itertools import groupby
def coverage():
    image_list=list(selected())
    frame_data=[]
    for file in ['early.tbl','frames.tbl']:
        a=Table.read(file,format='ascii.ipac')
        assert all(a['band']==2)
        for month in sorted({date[:7] for date in a['date_obs']}):
            group=a[[date[:7]==month for date in a['date_obs']]]
            frame_data.append([month,len(group),sum(x['date']==month for x in image_list),float(np.min(group['mjd_obs'])),float(np.max(group['mjd_obs']))])
    write('epochs.csv','month footprints selected first_mjd last_mjd',frame_data)
    print('Selected W2 frames',sum(row[2] for row in frame_data))
    gaia=pos([ID])[0]
    sky=[]
    for name in ['dr1','qr3']:
        with open('spherex_'+name+'.csv') as source:
            entries=list(csv.DictReader(source))
        for r in entries:
            # SIA includes comma-bearing cloud JSON in the final fields.
            # The needed columns end before that field.
            t=float(r['t_min'])
            dt=(t-REF)/YEAR
            predicted=gaia+dt*MOTION/3.6e6/[np.cos(np.deg2rad(gaia[1])),1]
            poly=np.array(r['s_region'].split()[2:],float).reshape(-1,2)
            assert np.allclose(poly[0],poly[-1])
            # Project the corners to a gnomonic plane at the propagated point.
            lon=np.deg2rad(poly[:,0]-predicted[0])
            lat=np.deg2rad(poly[:,1]);c=np.deg2rad(predicted[1])
            den=np.sin(c)*np.sin(lat)+np.cos(c)*np.cos(lat)*np.cos(lon)
            x=np.cos(lat)*np.sin(lon)/den
            y=(np.cos(c)*np.sin(lat)-np.sin(c)*np.cos(lat)*np.cos(lon))/den
            a=x[:-1]*y[1:]-x[1:]*y[:-1]
            inside=bool(np.all(a>=0) or np.all(a<=0))
            distance=np.min(np.abs(a)/np.hypot(np.diff(x),np.diff(y)))*206264.806
            d=r['energy_bandpassname'];b=float(r['em_min'])<=4.6e-6<=float(r['em_max'])
            sky.append([name,r['obs_id'],d,t,Time(t,format='mjd').isot[:10],int(inside),distance,int(b)])
    write('spherex_coverage.csv','release obs detector mjd date inside edge_distance_arcsec band_contains_4p6',sky)
    for rel in ('dr1','qr3'):
        rows=[s for s in sky if s[0]==rel]
        print(rel,len(rows),'dates',min(s[4]for s in rows),max(s[4]for s in rows),'coverage',sum(s[5]for s in rows),'band_contains_4.6',sum(s[5]*s[7] for s in rows),'min edge',min(s[6] for s in rows))
    print('SIA unique rows',len(set((x[0],x[1],x[2]) for x in sky)))
if __name__=='__main__':coverage()
