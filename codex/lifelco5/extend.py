from get import *
a=batch(dt.datetime(2023,3,4),dt.datetime(2023,4,17))
b=batch(dt.datetime(2023,7,18),dt.datetime(2023,9,1))
orig=json.load(open('../all.json'))
rows=sorted({r['id']:r for r in (a+orig+b)}.values(),key=lambda r:r['DATE_OBS'])
Path('../all.json').write_text(json.dumps(rows))
Path('all.json').write_text(json.dumps(strip(rows),indent=1))
