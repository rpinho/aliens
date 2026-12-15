from source import *
old=[r for q in json.load(open('../../lifeperiod/src/archive.json'))for r in q['rows']if '2025-04'in r['DATE_OBS']and r['FILTER']=='gp']
Path('april.json').write_text(json.dumps(old,indent=1))
