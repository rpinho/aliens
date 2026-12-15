"""Use only the packaged cutouts, exposure coordinates and archive query results."""
import search,measure,residual
search.run();measure.run();residual.run()
for row in search.query('kidsq'):
 if row['ID'].endswith('811.38'):print('KiDS blended entry',row['ID'],row['RAJ2000'],row['DECJ2000'])
import csv
rows=list(csv.DictReader(open('directions.csv')))
for q in rows:
 if q['band'] in ('r','i1','i2'):
  assert int(q['n_max_ge'])==0 and int(q['n_ctrl'])==28
 if q['core']=='0.3' and q['width']=='0.38':
  print(q['band'],round(100*float(q['excess']),2),'percent, exceeded by',q['n_max_ge'],'rotated controls of',q['n_ctrl'])
