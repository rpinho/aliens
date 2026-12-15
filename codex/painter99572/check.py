import json,csv
from pathlib import Path
def report(s):return json.loads(Path(s+'.json').read_text())
assert report('match')['passed'] and report('match')['geometry']==[1528,1,-1,0]
assert report('edge')['width']==1524
assert not report('fixed')['fixed']['passed'] and report('fixed')['fixed']['n_higher']==4713
assert not report('decision')['track_verified'] and abs(report('decision')['max_residual_hz']-19.94509)<.00001
rows=list(csv.DictReader(open('peaks.csv')))
assert len(rows)==6 and all(float(x['score'])>8 and int(x['control_ge'])==0 for x in rows)
assert [x['id'] for x in rows[:3]]==['70381','70387','70393']
assert [float(x['drift_Hz_s']) for x in rows[:3]]==[.04,-.07,-.09]
assert len(report('headers'))==6 and sum(len(x['reads']) for x in report('headers'))==210
print('six scan matches, inconsistent drift, third-visit check failed as recorded')
